"""Phase D data and independently parsed browser-download acceptance tests."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import unittest

from build_phase_d import OUTPUT, direct_route, group_by, products
from phase_b.common import BASELINE, ROOT, PHASE, ids, index, read_csv, read_json
from phase_c.build import PHASE_C

C = PHASE_C / 'generated'
B = PHASE / 'generated'


class PhaseD(unittest.TestCase):
    def test_projections_and_shapes(self):
        systems = read_json(OUTPUT / 'index.json')['systems']
        core = index(read_csv(C / 'rawdog_systems_core.csv'), 'source_id')
        selected = index(systems, 'source_id')
        self.assertEqual(core.keys(), selected.keys())
        self.assertEqual(len(selected), 59)
        self.assertEqual(sum(bool(r.get('preferred_distance_pc')) for r in systems), 55)
        self.assertEqual(selected['gaia-dr3:6050296829033196032']['gaia_dr3_id'], '6050296829033196032')
        self.assertIn('AR Scorpii', selected['gaia-dr3:6050296829033196032']['aliases'])
        self.assertEqual(selected['gaia-dr3:5946454415417964032']['distance_display_method'], 'model_dependent_sed')
        self.assertEqual(selected['gaia-dr3:855784912471554176']['distance_display_method'], 'geometric_posterior')
        self.assertIn('sky', selected['gaia-dr3:6050296829033196032'])
        self.assertIn('cmd', selected['gaia-dr3:6050296829033196032'])
        self.assertIn('radio_labels', selected['gaia-dr3:6050296829033196032'])
        self.assertIn('waveband', read_json(OUTPUT / 'polarization.json')[0])
        for json_name, source, key in [
            ('radio', C / 'radio_luminosities.csv', 'product_id'),
            ('polarization', B / 'polarization_measurements.csv', 'record_id'),
            ('xray', C / 'xray_luminosities.csv', 'measurement_id'),
            ('xray-direct', OUTPUT / 'xray_direct_flux_view.csv', 'product_id'),
        ]:
            base = index(read_csv(source), key)
            projection = index(read_json(OUTPUT / (json_name + '.json')), key)
            self.assertEqual(base.keys(), projection.keys())
            for record_id, row in projection.items():
                self.assertIn(row['source_id'], core)
                for field in row.keys() & base[record_id].keys():
                    self.assertEqual(row[field], base[record_id][field], (record_id, field))

    def test_source_links_and_evidence_grain(self):
        systems = read_json(OUTPUT / 'index.json')['systems']
        ledger = index(read_csv(BASELINE / 'rawdog_measurements.csv'), 'measurement_id')
        expected = group_by(read_csv(C / 'radio_luminosities.csv'), 'source_id')
        totals = Counter()
        for system in systems:
            sid = system['source_id']
            data = read_json(OUTPUT / 'sources' / (system['token'] + '.json'))
            self.assertEqual(data['adopted_distance']['source_id'], sid)
            self.assertEqual(data['radio'], expected[sid])
            pol = index(data['polarization'], 'record_id')
            for r in data['radio']:
                incoming = set(ids(r['input_measurement_ids']))
                self.assertTrue(all(ledger[mid]['source_id'] == sid for mid in incoming))
                for pid in data['polarization_links'].get(r['radio_record_id'], []):
                    self.assertIn(pol[pid]['measurement_id'], incoming)
            for name in ('radio', 'polarization', 'coordinates', 'xray', 'review'):
                self.assertTrue(all(record['source_id'] == sid for record in data[name]))
                totals[name] += len(data[name])
        self.assertEqual([totals[k] for k in ('radio', 'polarization', 'coordinates', 'xray')], [354, 628, 175, 58])
        by_id = index(systems, 'source_id')
        for sid in ('gaia-dr3:5515820034889610112', 'gaia-dr3:855784912471554176',
                    'gaia-dr3:6050296829033196032', 'gaia-dr3:1374430388449392000'):
            bundle = read_json(OUTPUT / 'sources' / (by_id[sid]['token'] + '.json'))
            self.assertTrue(bundle.get('supplemental_evidence'), sid)

    def test_askap_j1448_xray_evidence_and_classification(self):
        sid = 'name:askap-j144834-685644'
        sys = index(read_json(OUTPUT / 'index.json')['systems'], 'source_id')[sid]
        self.assertIn('magnetic_cv', ids(sys['classification_labels']))
        self.assertIn('long_period_radio_transient', ids(sys['classification_labels']))
        self.assertNotIn('preferred_distance_pc', sys)
        self.assertEqual(sys['has_xray_data'], 'True')
        bundle = read_json(OUTPUT / 'sources' / (sys['token'] + '.json'))
        self.assertFalse(bundle['xray'])
        evidence = index(bundle['xray_evidence'], 'measurement_id')
        self.assertEqual(evidence['swift-xrt-16696']['energy_band'], '0.2–10 keV')
        self.assertEqual(evidence['M07258']['value'], '0.011')
        fluxes = [row for row in evidence.values() if row['quantity'] == 'Model flux']
        self.assertEqual(len(fluxes), 12)
        self.assertEqual({r['observation_id'] for r in fluxes}, {'0953011101'})
        self.assertEqual({r['energy_band'] for r in fluxes}, {'Unspecified'})
        self.assertEqual(Counter(r['absorption'] for r in fluxes), {'absorbed': 6, 'unabsorbed': 6})
        self.assertEqual(evidence['mo26-xray-1kpc']['normalization_distance_pc'], '1000')
        download = index(read_csv(OUTPUT / 'askap_j1448_xray_measurements.csv'), 'measurement_id')
        self.assertEqual({mid: {k: v for k, v in r.items() if v} for mid, r in download.items()}, evidence)

    def test_conservative_and_coefficient_invariants(self):
        rows = read_json(OUTPUT / 'radio.json')
        selection = [r for r in rows if r.get('recommended_group_representative') == 'True']
        self.assertEqual(len(selection), 142)
        for field, value, count in [
            ('emission_category', 'unspecified', 67), ('publication_detection_status', 'unknown', 85),
            ('censoring', 'upper_limit', 20), ('rawdog_evidence_class', 'Marginal reported signal', 4),
            ('frequency_ghz', None, 49), ('distance_role', 'reference_normalization_only', 7),
        ]:
            self.assertEqual(sum(r.get(field) == value for r in selection), count, field)
        for row in rows:
            if row.get('distance_role') == 'reference_normalization_only':
                self.assertTrue(any(key.endswith('_at_1kpc_erg_s_hz') for key in row))
                self.assertNotIn('lnu_value_erg_s_hz', row)
                self.assertNotIn('lnu_limit_erg_s_hz', row)
            if row.get('censoring') in ('upper_limit', 'lower_limit'):
                self.assertNotIn('lnu_value_erg_s_hz', row)

    def test_direct_flux_explicit_absorption(self):
        rows = read_csv(OUTPUT / 'xray_direct_flux_view.csv')
        originals = index(read_csv(C / 'xray_direct_flux_routes.csv'), 'product_id')
        self.assertEqual({row['flux_measurement_id'] for row in rows}, {'M04371', 'M04372', 'M04778'})
        for row in rows:
            original = originals[row['product_id']]
            self.assertEqual({k: row[k] for k in original}, original)
            self.assertEqual(row['absorption_convention'], 'unabsorbed')
            self.assertEqual(row['absorption_evidence'], row['evidence_location'])
        self.assertEqual(direct_route({'spectral_model': 'power law', 'evidence_location': 'unknown'})['absorption_convention'], 'unknown')

    def test_reproducible_isolated_output(self):
        expected = products()
        with TemporaryDirectory(prefix='rawdog-phase-d-') as temporary:
            subprocess.run([sys.executable, str(ROOT / 'scripts/build_phase_d.py'), '--output', temporary],
                           check=True, capture_output=True)
            generated = Path(temporary)
            self.assertEqual(set(expected), {path.relative_to(generated).as_posix()
                                             for path in generated.rglob('*') if path.is_file()})
            for path in expected:
                self.assertEqual((generated / path).read_bytes(), (OUTPUT / path).read_bytes(), path)


def header(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return next(csv.reader(stream))


def verify_browser_downloads(directory):
    core = read_csv(C / 'rawdog_systems_core.csv')
    yz = next(r['source_id'] for r in core if r['source_name'] == 'YZ Cnc')
    checks = [
        ('systems', C / 'rawdog_systems_core.csv', 'source_id',
         lambda r: r['source_id'] == 'gaia-dr3:5946454415417964032', 1),
        ('radio', C / 'radio_luminosities.csv', 'product_id',
         lambda r: r['recommended_group_representative'] == 'True' and r['emission_category'] == 'continuum'
         and r['observable'] == 'flux_density' and r['frequency_ghz'] != ''
         and 1 <= float(r['frequency_ghz']) <= 10, 41),
        ('xray', C / 'xray_luminosities.csv', 'measurement_id', lambda r: r['source_id'] == yz, 3),
        ('direct', OUTPUT / 'xray_direct_flux_view.csv', 'product_id',
         lambda r: r['flux_measurement_id'] == 'M04778' and r['absorption_convention'] == 'unabsorbed', 1),
    ]
    for name, original, key, matches, count in checks:
        actual = directory / (name + '.csv')
        expected = [row for row in read_csv(original) if matches(row)]
        found = read_csv(actual)
        if header(actual) != header(original) or len(found) != count or index(found, key) != index(expected, key):
            raise ValueError(f'{name}: browser CSV headers, record IDs or exact values differ from source selection')
        print(f'Browser {name}: {len(found)} records, {len(header(actual))} columns, full-precision fields match')
    archive = directory / 'historical.zip'
    if sha256(archive.read_bytes()).hexdigest() != sha256((ROOT / 'data/RAWDOG-v1.0.4.zip').read_bytes()).hexdigest():
        raise ValueError('Historical browser archive download differs')
    print('Browser historical v1.0.4 archive: exact checksum match')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser-exports', type=Path)
    args = parser.parse_args()
    if args.browser_exports:
        verify_browser_downloads(args.browser_exports)
    unittest.main(argv=[sys.argv[0]], verbosity=2)

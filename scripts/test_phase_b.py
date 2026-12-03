#!/usr/bin/env python3
"""Check the additive Phase B projections, provenance, and frozen release invariants."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.table import Table
from astropy.time import Time

from phase_b.build import products
from phase_b.common import BASELINE, PHASE, ROOT, flux_unit, ids, index, read_csv, read_json
from phase_b.xray import linearize
import table_coordinates

GENERATED = PHASE / 'generated'
GPM_ECSV = None
BARRETT_INPUT = None
ARCHIVE_ONLY = False


def baseline(name):
    return read_csv(BASELINE / (name + '.csv'))


def generated(name):
    return read_csv(GENERATED / (name + '.csv'))


def numeric(row, key):
    return Decimal(row[key])


class RadioCorrections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.radio = index(generated('radio_measurements'), 'record_id')
        cls.preview = index(generated('radio_observations_preview'), 'observation_id')
        cls.before = index(baseline('rawdog_radio_observations'), 'observation_id')

    def test_racs_mid_is_image_peak_at_its_own_frequency(self):
        row = self.radio['R0081']
        preview = self.preview['R0081']
        self.assertEqual((row['observable'], row['statistic'], row['scope']), (
            'image_peak_brightness', 'image_peak', 'continuum_image'))
        self.assertEqual((row['original_value'], row['original_error_plus'], row['original_unit']),
                         ('22.9', '2.3', 'mJy beam-1'))
        self.assertEqual((numeric(row, 'value'), numeric(row, 'adopted_error_plus')), (22900, 2300))
        self.assertEqual((row['frequency_nominal_center_ghz'], row['frequency_nominal_bandwidth_ghz']),
                         ('1.365', '0.288'))
        self.assertEqual((row['frequency_low_ghz'], row['frequency_high_ghz']), ('1.221', '1.509'))
        self.assertTrue(row['frequency_bounds_type'].startswith('derived_nominal_'))
        self.assertEqual(preview['radio_band_ghz_as_reported'], '1.365')
        self.assertEqual(preview['flux_density_uJy'], '')
        self.assertEqual(numeric(preview, 'peak_brightness_uJy'), 22900)
        self.assertNotIn('0.856–2.110', str(preview))
        self.assertEqual(row['legacy_frequency_text'], '0.856-2.110')

    def test_ten_hewitt_setups_and_compilation_are_separate(self):
        expected = {oid for oid, row in self.before.items() if 'Hewitt+20' in ids(row['radio_reference_keys'])}
        actual = {oid for oid, row in self.radio.items() if row['frequency_reference_source'] == 'Hewitt+20'}
        self.assertEqual(len(expected), 10)
        self.assertEqual(actual, expected)
        for oid in expected:
            row = self.radio[oid]
            self.assertEqual((row['frequency_reference_ghz'], row['frequency_nominal_bandwidth_ghz']),
                             ('1.284', '0.856'))
            self.assertEqual(row['frequency_reference_type'], 'nominal_center')
            self.assertEqual((row['frequency_low_ghz'], row['frequency_high_ghz']), ('0.856', '1.712'))
            self.assertEqual(row['frequency_compilation_reference_key'], 'Ridder+23')
            self.assertTrue(row['frequency_bounds_type'].startswith('derived_nominal_'))
            self.assertEqual(self.preview[oid]['radio_band_ghz_as_reported'], '1.284')
        self.assertEqual(self.radio['R0051']['frequency_compilation_low_ghz'], '0.43')
        self.assertEqual(self.radio['R0061']['frequency_compilation_low_ghz'], '0.86')
        self.assertEqual(self.radio['R0097']['frequency_nominal_center_ghz'], '')

    def test_mjd_and_calendar(self):
        expected = {
            'R0054': ('56984.28431', '2014-11-23T06:49:24.384'),
            'R0055': ('56985.22726', '2014-11-24T05:27:15.264'),
            'R0057': ('57029.43229', '2015-01-07T10:22:29.856'),
            'R0058': ('57028.06830', '2015-01-06T01:38:21.120'),
        }
        for oid, (mjd, when) in expected.items():
            with self.subTest(observation_id=oid):
                row, shown = self.radio[oid], self.preview[oid]
                self.assertEqual((row['time_mjd'], row['time_scale'], row['time_mjd_precision_days']),
                                 (mjd, 'UTC', '0.00001'))
                self.assertLess(abs((Time(row['time_iso'], scale='utc') - Time(mjd, format='mjd', scale='utc')).sec),
                                1e-5)
                self.assertEqual(Time(mjd, format='mjd', scale='utc').isot, when)
                self.assertIn(when[:10], shown['flux_method_and_state'])
                self.assertIn(mjd, shown['flux_method_and_state'])
                self.assertEqual(shown['radio_band_ghz_as_reported'], '7.976-12.022')

    def test_derived_ratio_is_not_paper_statistic_or_catalog_label(self):
        for oid, ratio, statistic, qualifier in (
            ('R0044', 6.8, '86.8', '='), ('R0040', 569.2222222, '99.9', '>'),
            ('R0017', 30.5625, '99.9', '>'),
        ):
            row = self.radio[oid]
            self.assertAlmostEqual(float(row['flux_to_uncertainty_ratio']), ratio)
            self.assertEqual((row['publication_significance'], row['publication_significance_qualifier']),
                             (statistic, qualifier))
            self.assertIn('polarized-flux', row['publication_significance_definition'])
            self.assertEqual(row['publication_detection_status'], 'detection')
            self.assertEqual(row['rawdog_evidence_class'], self.before[oid]['radio_evidence_label'])
            self.assertEqual(row['rawdog_evidence_rationale_status'], 'historical_rationale_unresolved')
        for oid in ('R0076', 'R0065', 'R0081', 'R0098'):
            self.assertEqual(self.radio[oid]['flux_to_uncertainty_ratio'], '')
        self.assertEqual(sum(row['publication_evidence_reference_key'] == 'Barrett+20'
                             for row in self.radio.values()), 44)
        hya = self.radio['R0012']
        self.assertEqual(hya['publication_detection_status'], 'detection')
        self.assertEqual(hya['rawdog_evidence_class'], 'Marginal reported signal')

    def test_uncertainty_origins_and_limits(self):
        for oid, original, used, inflated in (
            ('R0058', '5.7', '5.8', 'true'), ('R0075', '30', '81', 'true'), ('R0074', '20', '20', 'false'),
        ):
            row = self.radio[oid]
            self.assertEqual(numeric(row, 'standardized_error_plus'), Decimal(original))
            self.assertEqual(numeric(row, 'adopted_error_plus'), Decimal(used))
            self.assertEqual(row['compilation_numerical_inflation'], inflated)
            self.assertEqual(row['compilation_reference_key'], 'Ridder+23')
        self.assertEqual(self.radio['R0075']['original_error_plus'], '0.03')
        for oid, limit, rms in (('R0065', '10.2', '3.4'), ('R0083', '11.4', '3.8')):
            row = self.radio[oid]
            self.assertEqual((row['unit'], row['censoring'], row['value']), ('uJy beam-1', 'upper_limit', ''))
            self.assertEqual((row['limit_value'], row['limit_sigma'], row['image_rms_ujy_per_beam']),
                             (limit, '3', rms))
        self.assertEqual(self.radio['R0083']['legacy_measurement_ids'], 'M04095')
        self.assertEqual(self.radio['R0083']['measurement_ids'], 'M04100; M04023')
        self.assertEqual(self.radio['R0083']['measurement_link_kind'], 'supporting_context')
        for oid in ('R0049', 'R0050', 'R0062', 'R0063', 'R0068', 'R0069'):
            self.assertEqual(self.radio[oid]['unit'], 'uJy beam-1')
            self.assertIn('consistent with point sources', self.radio[oid]['qualification'])

    def test_pulse_envelopes_and_individual_emu_bursts(self):
        ilt, finer = self.radio['R0078'], self.radio['R0078:1s']
        self.assertEqual((ilt['scope'], ilt['statistic'], ilt['censoring'], ilt['time_resolution_s']),
                         ('pulse_snapshot', 'pulse_peak_range', 'none', '8'))
        self.assertEqual((numeric(ilt, 'range_low'), numeric(ilt, 'range_high'), ilt['event_count']),
                         (41000, 256000, '7'))
        self.assertEqual((numeric(finer, 'value'), finer['unit'], finer['time_resolution_s']),
                         (431000, 'uJy beam-1', '1'))
        pulses = [row for oid, row in self.radio.items() if oid.startswith('R0078:pulse')]
        self.assertEqual(len(pulses), 7)
        self.assertEqual(sum(row['missing_reason'] == 'disputed_transcription' for row in pulses), 1)
        envelope = self.radio['R0077']
        self.assertEqual((envelope['statistic'], envelope['censoring'], envelope['time_resolution_s']),
                         ('observed_peak_envelope', 'none', '2'))
        self.assertEqual(numeric(envelope, 'range_high'), 15000)
        image = self.radio['R0097']
        self.assertEqual((numeric(image, 'value'), image['scope']), (760, 'continuum_image'))
        self.assertEqual((image['publication_value'], image['publication_unit']), ('0.76', 'mJy'))
        burst = self.radio['M07200']
        self.assertEqual((numeric(burst, 'value'), burst['scope']), (6270, 'individual_burst'))
        self.assertEqual(flux_unit('Jy s'), ('fluence', 'uJy s', Decimal(1000000)))
        self.assertEqual(flux_unit('mJy beam-1'), ('image_peak_brightness', 'uJy beam-1', Decimal(1000)))

    def test_gpm_ids_and_stored_maxima(self):
        spec = read_json(PHASE / 'radio_context.json')['pulse_data']
        for oid, expected in spec['groups'].items():
            row = self.radio[oid]
            self.assertEqual(row['statistic'], 'maximum_fitted_pulse_peak')
            self.assertEqual(int(row['event_count']), expected['count'])
            self.assertEqual(row['publication_unit'], 'Jy')
            self.assertEqual(numeric(row, 'value'), Decimal(expected['author_value_jy']) * 1000000)
            self.assertEqual(numeric(row, 'frequency_reference_ghz') * 1000,
                             Decimal(expected['frequency_mhz']))
            self.assertEqual(row['adopted_error_plus'], '')
            self.assertEqual((row['frequency_low_ghz'], row['frequency_high_ghz']), ('', ''))

    def test_gpm_against_authors_ecsv(self):
        if GPM_ECSV is None:
            self.skipTest('Provide the published toas.ecsv with --gpm-ecsv for the source-data regression')
        spec = read_json(PHASE / 'radio_context.json')['pulse_data']
        self.assertEqual(sha256(GPM_ECSV.read_bytes()).hexdigest(), spec['sha256'])
        table = Table.read(GPM_ECSV, format='ascii.ecsv')
        self.assertEqual(table['fitted_peak_flux_density'].unit, u.Jy)
        for oid, expected in spec['groups'].items():
            frequency = float(expected['frequency_mhz'])
            rows = [r for r in table if r['telescope'] == expected['telescope']
                    and abs(float(r['freq']) - frequency) < 1e-8]
            self.assertEqual(len(rows), expected['count'])
            peak = max(rows, key=lambda r: r['fitted_peak_flux_density'])
            self.assertEqual(str(peak['ObsID']), expected['author_observation_id'])
            self.assertAlmostEqual(float(peak['fitted_peak_flux_density']), float(self.radio[oid]['publication_value']))
            self.assertAlmostEqual(float(peak['ToA']), float(self.radio[oid]['time_mjd']))


class XrayCorrections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = index(generated('xray_measurements'), 'measurement_id')

    def test_scaled_log_and_band(self):
        rows = self.rows
        self.assertEqual((rows['M07159']['original_value'], rows['M07159']['original_representation']),
                         ('1.4', 'scaled_1e30'))
        self.assertEqual(numeric(rows['M07159'], 'value'), Decimal('1.4e30'))
        self.assertAlmostEqual(float(rows['M06586']['value']) / 1e32, 7.943282347, places=8)
        self.assertEqual((rows['M06586']['spectral_model'], rows['M06586']['component']),
                         ('blackbody', 'soft X-ray component'))
        self.assertEqual(rows['M06586']['energy_type'], 'unspecified')
        self.assertEqual((rows['M06580']['energy_low_kev'], rows['M06580']['energy_high_kev']), ('0.3', '10'))
        test = {'value_numeric': '30', 'lower_bound': '29', 'upper_bound': '31',
                'error_minus': '0.2', 'error_plus': '0.3'}
        transformed = linearize(test, 'log10')
        self.assertEqual(numeric(transformed, 'lower_bound'), Decimal('1e29'))
        self.assertEqual(numeric(transformed, 'upper_bound'), Decimal('1e31'))
        self.assertAlmostEqual(float(transformed['error_minus']) / 1e30, 1 - 10**(-.2), places=8)
        self.assertAlmostEqual(float(transformed['error_plus']) / 1e30, 10**.3 - 1, places=8)

    def test_published_and_adopted_distance_roles(self):
        published, existing = (self.rows[mid] for mid in ('M06052', 'M06053'))
        self.assertEqual(numeric(published, 'published_distance_pc'), 300)
        self.assertEqual(published['existing_distance_input_measurement_id'], '')
        self.assertEqual(numeric(published, 'value'), Decimal('1.4e32'))
        self.assertEqual(existing['published_distance_pc'], '')
        self.assertEqual(existing['existing_distance_input_measurement_id'], 'M05976')
        self.assertEqual(existing['input_flux_measurement_id'], 'M06051')
        self.assertEqual(numeric(existing, 'value'), Decimal('7.89e31'))
        self.assertNotEqual(existing['derivation_route'], published['derivation_route'])

    def test_distances_limits_and_unavailable(self):
        original = index(baseline('xray_luminosity_input'), 'measurement_id')
        self.assertEqual(self.rows.keys(), original.keys())
        self.assertEqual(Counter(r['record_kind'] for r in self.rows.values()), {
            'scalar': 36, 'censored': 9, 'distance_normalization': 6, 'interval': 1, 'unavailable': 6,
        })
        self.assertEqual(sum(r['censoring'] == 'upper_limit' for r in self.rows.values()), 10)
        for mid, row in self.rows.items():
            self.assertEqual(row['original_value'], original[mid]['value_numeric'])
            self.assertEqual(row['original_unit'], original[mid]['unit'])
            self.assertEqual(row['original_text'], original[mid]['value_text'])
            if row['censoring'] != 'none' or row['record_kind'] in ('distance_normalization', 'unavailable'):
                self.assertEqual(row['value'], '')
            if row['record_kind'] == 'unavailable':
                self.assertEqual(row['censoring'], 'none')
        ilt = self.rows['M04373']
        self.assertEqual((ilt['normalization_limit_low'], ilt['normalization_limit_high']), ('1.0e30', '1.6e30'))
        self.assertEqual((ilt['limit_value'], ilt['range_low'], ilt['range_high']), ('', '', ''))
        self.assertEqual(self.rows['M04492']['uncertainty_basis'], 'distance_only_on_upper_limit')


class Integrity(unittest.TestCase):
    def test_versioned_schema(self):
        schema = read_json(PHASE / 'schema.json')
        self.assertEqual(schema['schema_version'], '1.0.0')
        for filename, table in schema['tables'].items():
            rows = read_csv(GENERATED / filename)
            self.assertEqual(list(rows[0]), table['columns'])
            keys = [tuple(row[key] for key in table['primary_key']) for row in rows]
            self.assertEqual(len(keys), len(set(keys)), filename)
            self.assertTrue(all(all(key) for key in keys))
            for row in rows:
                for key, value in row.items():
                    if not value:
                        continue
                    spec = schema['field_definitions'][key]
                    if 'enum' in spec:
                        self.assertIn(value, spec['enum'], (filename, key))
                    if spec['type'] == 'decimal':
                        self.assertTrue(Decimal(value).is_finite())
                    if spec['type'] == 'integer':
                        int(value)
                    if spec['type'] == 'boolean':
                        self.assertIn(value, ('true', 'false'))
                    if spec['type'] == 'json':
                        self.assertIsInstance(json.loads(value), dict)

    def test_frozen_and_packaged_checksums(self):
        release_manifest = BASELINE / 'SHA256SUMS.txt'
        emission_manifest = BASELINE / 'EMISSION_SHA256SUMS.txt'
        for manifest, directory in ((release_manifest, ROOT), (emission_manifest, BASELINE)):
            for entry in manifest.read_text().splitlines():
                expected, file = entry.split(maxsplit=1)
                self.assertEqual(sha256((directory / file).read_bytes()).hexdigest(), expected, file)
        if not ARCHIVE_ONLY:
            archive = ROOT / 'data/RAWDOG-v1.0.4.zip'
            self.assertEqual(sha256(archive.read_bytes()).hexdigest(),
                             '2ac295fa97d8efc249e9c63cb47c367986d747eb120a10215d29c7325d9053fb')
            with ZipFile(archive) as release:
                self.assertIsNone(release.testzip())
        for entry in (GENERATED / 'SHA256SUMS.txt').read_text().splitlines():
            expected, file = entry.split(maxsplit=1)
            self.assertEqual(sha256((GENERATED / file).read_bytes()).hexdigest(), expected, file)

    def test_full_phase_b_regeneration(self):
        if BARRETT_INPUT is None:
            self.skipTest('External Barrett Table 1 input required for full Phase B regeneration')
        for name, content in products(BARRETT_INPUT).items():
            self.assertEqual((GENERATED / name).read_bytes(), content, name)

    def test_identifiers_membership_references_and_duplicate_group(self):
        sources = index(baseline('rawdog_source_summary'), 'source_id')
        observations = index(baseline('rawdog_radio_observations'), 'observation_id')
        measurements = index(baseline('rawdog_measurements'), 'measurement_id')
        references = index(baseline('rawdog_references'), 'key')
        reference_ids = index(references.values(), 'id')
        self.assertEqual(tuple(map(len, (sources, observations, measurements, references, reference_ids))),
                         (59, 100, 7219, 672, 672))
        excluded = index(baseline('rawdog_excluded_counterparts'), 'audit_source_id')
        self.assertEqual(len(excluded), 1)
        self.assertEqual(sum(r['source_id'] in excluded for r in measurements.values()), 74)
        self.assertTrue(all(r['source_id'] in sources or r['source_id'] in excluded for r in measurements.values()))
        for row in measurements.values():
            self.assertTrue(all(key in references for key in ids(row['reference_key'])))
            self.assertTrue(all(key in reference_ids for key in ids(row['reference_ids'])))
        compat = index(generated('radio_observations_preview'), 'observation_id')
        self.assertEqual(compat.keys(), observations.keys())
        self.assertEqual(tuple(next(iter(compat.values()))), tuple(next(iter(observations.values()))))
        radio = index(generated('radio_measurements'), 'record_id')
        summaries = {key for key, row in radio.items() if row['record_origin'] == 'observation_summary'}
        self.assertEqual(summaries, observations.keys())
        self.assertEqual(len({(radio[key]['legacy_ingestion_batch'], radio[key]['legacy_row_number'])
                              for key in summaries}), 100)
        for row in radio.values():
            self.assertIn(row['source_id'], sources)
            for mid in ids(row['measurement_ids']) + ids(row['legacy_measurement_ids']):
                self.assertEqual(measurements[mid]['source_id'], row['source_id'], row['record_id'])
            self.assertTrue(all(key in references for key in ids(row['reference_keys'])), row['record_id'])
            if row['censoring'] in ('upper_limit', 'lower_limit'):
                self.assertNotEqual(row['limit_value'], '')
                self.assertEqual(row['value'], '')
        registry = read_json(PHASE / 'identifier_registry.json')
        [retired] = registry['retired_observations']
        self.assertEqual(retired['observation_id'], 'R0080')
        self.assertNotIn(retired['observation_id'], observations)
        if not ARCHIVE_ONLY:
            previous = index(read_csv(ROOT / 'data/v1.0.1/rawdog_radio_observations.csv'), 'observation_id')
            after_withdrawal = index(read_csv(ROOT / 'data/v1.0.2/rawdog_radio_observations.csv'), 'observation_id')
            self.assertEqual(previous['R0080']['source_id'], retired['source_id'])
            self.assertNotIn('R0080', after_withdrawal)
        fingerprints = defaultdict(list)
        for mid, row in measurements.items():
            fingerprints[tuple(value for key, value in row.items() if key != 'measurement_id')].append(mid)
        actual = {frozenset(group) for group in fingerprints.values() if len(group) > 1}
        qualified = {frozenset((r['measurement_id'], r['related_measurement_id']))
                     for r in registry['ledger_duplicate_relationships']}
        self.assertEqual(actual, qualified)

    def test_full_review_history_and_corrected_projection_are_consistent(self):
        old = index(baseline('rawdog_review_issues'), 'issue_id')
        annotated = index(generated('review_register'), 'issue_id')
        for key, row in old.items():
            self.assertEqual(row, {field: annotated[key][field] for field in row})
        self.assertEqual(sum(r['issue_state'] == 'Open' for r in annotated.values()), 315)
        corrections = index(generated('correction_register'), 'record_id')
        self.assertTrue({'R0081', 'R0054', 'R0055', 'R0057', 'R0058', 'M06580', 'M06586', 'M07159', 'M06052',
                         'M06053'} <= corrections.keys())
        for row in corrections.values():
            self.assertTrue(all(row.values()))
        payload = read_json(GENERATED / 'emission_evidence.json')
        radio = index([row for sys in payload['systems'] for row in sys['radio']], 'observation_id')
        self.assertEqual(radio, index(generated('radio_observations_preview'), 'observation_id'))
        xray = index([row for sys in payload['systems'] for row in sys['xray']], 'measurement_id')
        self.assertEqual(xray['M06580']['band_label'], '0.3–10 keV')
        self.assertIn('RAWDOG flux-based calculation', xray['M06053']['distance_label'])

    def test_polarization_links_and_sign_conventions(self):
        ledger = index(baseline('rawdog_measurements'), 'measurement_id')
        rows = index(generated('polarization_measurements'), 'record_id')
        for row in rows.values():
            original = ledger[row['measurement_id']]
            self.assertEqual(row['source_id'], original['source_id'])
            self.assertEqual(row['original_value'], original['value_numeric'])
            self.assertEqual(row['original_unit'], original['unit'])
        self.assertEqual((rows['M07202']['value'], rows['M07202']['sign_convention']), ('-0.58', 'IAU'))
        linear_limit = rows['M07222']
        self.assertEqual((linear_limit['limit_value'], linear_limit['sign_representation'],
                          linear_limit['sign_convention']), ('0.16', 'unsigned', ''))
        limits = [row for row in rows.values() if row['measurement_id'] == 'M04363']
        self.assertEqual([r['limit_value'] for r in limits], ['0.016', '0.016', '0.042'])
        self.assertTrue(all(row['censoring'] == 'upper_limit' and row['value'] == '' for row in limits))
        self.assertTrue(any(row['observable'] == 'stokes_brightness' for row in rows.values()))
        self.assertTrue(any(row['observable'] == 'stokes_flux_density' for row in rows.values()))
        for mid, band in (
            ('M07049', 'optical'), ('M07050', 'optical'), ('M05771', 'optical'),
            ('M04066', 'optical'), ('M07030', 'radio'), ('M07202', 'radio'),
        ):
            self.assertEqual(rows[mid]['waveband'], band, mid)
        self.assertEqual(
            (rows['M07050']['observable'], rows['M07050']['availability'],
             rows['M07050']['limit_value'], rows['M07050']['censoring']),
            ('polarization_context', 'text_only', '', 'none'),
        )

    def test_coordinates_scientific_equivalence_and_provenance(self):
        rows = {(r['source_id'], r['coordinate_product']): r for r in generated('coordinates')}
        self.assertEqual(len(rows), 175)
        released_path = ROOT / 'assets/table_coordinates_fk5_j2000.csv'
        original = index(read_csv(released_path), 'source_id')
        recreated = index(list(csv.DictReader(
            table_coordinates.products()['assets/table_coordinates_fk5_j2000.csv'].splitlines()
        )), 'source_id')
        self.assertEqual(recreated.keys(), original.keys())
        for sid, baseline_row in original.items():
            other = recreated[sid]
            provenance = rows[sid, 'website_table']
            for key in ('ra_deg', 'dec_deg', 'galactic_l_deg', 'galactic_b_deg'):
                self.assertEqual(provenance[key], baseline_row[key])
                self.assertAlmostEqual(float(baseline_row[key]), float(other[key]), places=11)
            def position(row):
                return SkyCoord(float(row['ra_deg']) * u.deg, float(row['dec_deg']) * u.deg, frame='fk5')
            self.assertLess(position(baseline_row).separation(position(other)).arcsec, 1e-6)
        ugem = rows['gaia-dr3:674214551557961984', 'website_table']
        gpm = rows['gaia-dr3:3045265579628659968', 'website_table']
        askap = rows['name:askap-j144834-685644', 'website_table']
        self.assertEqual((ugem['input_coordinate_frame'], ugem['procedure']),
                         ('FK5', 'retain_qualified_fk5_input'))
        self.assertEqual((gpm['equinox'], gpm['reference_epoch'], gpm['pm_ra_cosdec_mas_yr']),
                         ('J2000', 'J2016.0', ''))
        self.assertEqual((askap['frame'], askap['reference_epoch'], askap['gaia_dr3_id']),
                         ('FK5_assumed', '', ''))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument('--gpm-ecsv', type=Path)
    parser.add_argument('--barrett-table1', type=Path)
    parser.add_argument('--archive-only', action='store_true')
    options, unittest_args = parser.parse_known_args()
    GPM_ECSV = options.gpm_ecsv
    BARRETT_INPUT = options.barrett_table1
    ARCHIVE_ONLY = options.archive_only
    unittest.main(argv=[sys.argv[0], *unittest_args])

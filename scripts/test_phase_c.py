"""Phase C regressions for derived values, provenance, and historical compatibility."""
from collections import Counter
from math import pi
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import unittest

from astropy import units as u

from phase_b.common import BASELINE, PHASE, ROOT, ids, index, read_csv, read_json
from phase_c import radio
from phase_c.build import PHASE_B, PHASE_C, products

OUT = PHASE_C / 'generated'


class PhaseC(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.system = index(read_csv(BASELINE / 'rawdog_source_summary.csv'), 'source_id')
        cls.measurement = index(read_csv(BASELINE / 'rawdog_measurements.csv'), 'measurement_id')
        cls.refs = index(read_csv(BASELINE / 'rawdog_references.csv'), 'key')
        cls.distance = index(read_csv(OUT / 'adopted_distances.csv'), 'source_name')
        cls.radio = index(read_csv(OUT / 'radio_luminosities.csv'), 'radio_record_id')
        cls.xray = index(read_csv(OUT / 'xray_luminosities.csv'), 'measurement_id')

    def test_distance_adoptions_and_uncertainty(self):
        d = self.distance
        self.assertEqual(len(d), 59)
        self.assertEqual(sum(bool(row['distance_pc']) for row in d.values()), 51)
        for name, mid, central, low, high in [
            ('GLEAM-X J0704-37', 'M04418', 380, 370, 390),
            ('ILT J1101+5521', 'M04294', 503.860168, 394.788361, 651.67334),
            ('ASKAP J174508.9-505149', 'M04669', 322, 261, 392),
        ]:
            row = d[name]
            self.assertEqual(row['distance_measurement_id'], mid)
            self.assertEqual([float(row[key]) for key in ('distance_pc', 'distance_lower_pc', 'distance_upper_pc')],
                             [central, low, high])
            self.assertEqual(row['source_id'], self.measurement[mid]['source_id'])
        self.assertEqual(d['ILT J1101+5521']['distance_uncertainty_representation'], 'posterior_quantiles')
        self.assertEqual(d['GLEAM-X J0704-37']['distance_kind'], 'model_dependent')
        self.assertEqual(float(d['GLEAM-X J0704-37']['baseline_distance_pc']), 3010.02051)
        for name in ('ASKAP J144834-685644', 'GPM J071507-114153'):
            self.assertEqual(d[name]['distance_pc'], '')
            self.assertTrue(d[name]['missing_distance_reason'])
        for sid, s in self.system.items():
            if s['source_name'] not in ('GLEAM-X J0704-37', 'ASKAP J174508.9-505149'):
                self.assertEqual(s['distance_measurement_ids'], d[s['source_name']]['distance_measurement_id'])
                if s['preferred_distance_pc']:
                    self.assertEqual(float(s['preferred_distance_pc']), float(d[s['source_name']]['distance_pc']))
        distance_records = index(read_csv(OUT / 'distance_evidence.csv'), 'distance_measurement_id')
        self.assertTrue({'M04422', 'M04295', 'M04296', 'M04297', 'M04298', 'M04668',
                         'M07275', 'M07283', 'M07324', 'M07325'} <= distance_records.keys())
        for mid, row in distance_records.items():
            self.assertEqual(row['source_id'], self.measurement[mid]['source_id'])

    def test_radio_units_and_phase_a_values(self):
        for rid, expected in [('R0076', 6.254e26), ('R0041', 4.932e26), ('R0018', 4.518e25),
                              ('R0032', 1.776e25), ('R0088', 5.586e24)]:
            row = self.radio[rid]
            flux, distance = float(row['flux_value_ujy']) * u.uJy, float(row['distance_pc']) * u.pc
            lnu = (4 * pi * distance**2 * flux).to_value(u.erg / u.s / u.Hz)
            self.assertAlmostEqual(float(row['lnu_value_erg_s_hz']) / lnu, 1, places=9)
            self.assertAlmostEqual(float(row['nu_lnu_value_erg_s']) / expected, 1, places=3)
        ar = self.radio['R0076']
        self.assertEqual((float(ar['flux_range_low_ujy']), float(ar['flux_range_high_ujy'])), (5000, 12000))
        self.assertEqual(ar['flux_error_minus_ujy'], '')

    def test_distance_normalizations_and_missing_uncertainty(self):
        for rid, count in [('R0098', 5), ('R0099', 179), ('R0100', 26), ('R0101', 17)]:
            row = self.radio[rid]
            self.assertEqual(int(row['event_count']), count)
            self.assertEqual(row['distance_pc'], '')
            self.assertEqual(row['lnu_value_erg_s_hz'], '')
            self.assertEqual(row['distance_role'], 'reference_normalization_only')
            self.assertEqual(float(row['normalization_distance_pc']), 1000)
            self.assertEqual(row['emission_category'], 'maximum_pulse')
            self.assertEqual(row['flux_error_minus_ujy'], '')
            expected = radio.RADIO_FACTOR * 1e6 * float(row['flux_value_ujy'])
            self.assertEqual(float(row['lnu_value_at_1kpc_erg_s_hz']), expected)
        self.assertEqual(self.radio['R0097']['distance_pc'], '')
        self.assertTrue(self.radio['R0097']['lnu_value_at_1kpc_erg_s_hz'])
        self.assertEqual(self.radio['R0097']['emission_category'], 'continuum')
        self.assertEqual(self.radio['M07200']['emission_category'], 'burst')

    def test_image_decisions_and_disputed_pulse(self):
        images = index(read_csv(OUT / 'radio_image_brightness.csv'), 'radio_record_id')
        for rid in ('R0049', 'R0068', 'R0065', 'R0083', 'R0078', 'R0078:1s', 'R0081'):
            self.assertEqual(images[rid]['conversion_status'], 'eligible')
            self.assertEqual(images[rid]['image_unit'], 'uJy beam-1')
        self.assertEqual(float(images['R0081']['integration_s']), 900)
        self.assertEqual(float(images['R0078:1s']['time_resolution_s']), 1)
        self.assertEqual(float(images['R0078']['time_resolution_s']), 8)
        self.assertEqual(float(self.radio['R0078']['frequency_ghz']), 0.144)
        self.assertEqual(images['R0077']['conversion_status'], 'withheld')
        self.assertEqual(images['R0078:pulse7']['withheld_reason'], 'disputed_ilt_pulse_amplitude')
        self.assertEqual(self.radio['R0078:pulse7']['lnu_value_erg_s_hz'], '')
        self.assertEqual(self.radio['R0077']['lnu_range_high_erg_s_hz'], '')
        self.assertEqual(float(images['R0083']['image_rms_ujy_beam']), 3.8)
        self.assertEqual(float(images['R0083']['flux_limit_ujy']), 11.4)

    def test_negative_flux_eligibility(self):
        sample = {'record_id': 'test', 'value': '1000', 'range_low': '', 'range_high': '',
                  'limit_value': '', 'unit': 'uJy'}
        cases = [
            ('image_peak_brightness', 'uJy beam-1', 'radio_image_peak', 'withheld'),
            ('flux_density', 'uJy', 'radio_stokes_v_flux_density', 'ineligible'),
            ('flux_density', 'uJy', 'radio_flux_density_RR', 'ineligible'),
            ('fluence', 'uJy s', 'radio_fluence', 'ineligible'),
        ]
        for observable, unit, parameter, expected in cases:
            self.assertEqual(radio.flux_decision(
                {**sample, 'observable': observable, 'unit': unit}, {'parameter': parameter}, {})[0], expected)

    def test_censoring_and_distance_only_endpoints(self):
        for rid in ('M04481', 'M06021', 'M06286'):
            row = self.radio[rid]
            self.assertEqual(row['censoring'], 'upper_limit')
            self.assertEqual(row['publication_detection_status'], 'non_detection')
            self.assertEqual(row['lnu_value_erg_s_hz'], '')
            self.assertTrue(row['lnu_limit_erg_s_hz'])
            self.assertTrue(row['lnu_limit_distance_only_lower_erg_s_hz'])
        missing = self.radio['R0079']
        self.assertEqual(missing['eligibility_status'], 'unavailable')
        self.assertEqual(missing['lnu_limit_erg_s_hz'], '')
        self.assertEqual(missing['lnu_value_erg_s_hz'], '')
        limit = self.radio['M04481']
        self.assertEqual(float(limit['lnu_limit_distance_only_lower_erg_s_hz']),
                         radio.RADIO_FACTOR * 370**2 * 30)
        self.assertEqual(limit['lnu_combined_statistical_error_erg_s_hz'], '')

    def test_independence_and_alternative_distances(self):
        alt = read_csv(OUT / 'radio_alternative_distances.csv')
        default = read_csv(OUT / 'radio_analysis_sample.csv')
        self.assertEqual(len(default), len({r['observation_group_id'] for r in default}))
        self.assertEqual(len(default), len({r['equivalence_group_id'] for r in default}))
        self.assertTrue({r['product_id'] for r in alt}.isdisjoint(r['product_id'] for r in default))
        self.assertTrue(all(r['recommended_group_representative'] == 'False' for r in alt))
        self.assertEqual(self.radio['R0078:1s']['parent_record_id'], 'R0078:pulse3')
        self.assertEqual(self.radio['R0078:1s']['observation_group_id'], self.radio['R0078:pulse3']['observation_group_id'])
        self.assertEqual(self.radio['M01987']['equivalence_group_id'], self.radio['R0024']['equivalence_group_id'])
        self.assertEqual(self.radio['M01987']['recommended_group_representative'], 'False')
        [ilt] = [r for r in alt if r['radio_record_id'] == 'R0078:pulse3']
        self.assertEqual(ilt['distance_measurement_id'], 'M04296')
        self.assertEqual(float(ilt['distance_pc']), 333)
        self.assertEqual(ilt['observation_group_id'], self.radio['R0078:pulse3']['observation_group_id'])
        scale = (333 / 503.860168) ** 2
        self.assertAlmostEqual(float(ilt['lnu_value_erg_s_hz']) / float(
            self.radio['R0078:pulse3']['lnu_value_erg_s_hz']), scale)
        [gleam] = [r for r in alt if r['radio_record_id'] == 'M04481']
        self.assertEqual(gleam['distance_measurement_id'], 'M04422')
        self.assertEqual(gleam['censoring'], 'upper_limit')
        self.assertEqual(read_json(OUT / 'aru_ma_setup_duplicate_relationships.json'),
                         read_json(PHASE / 'identifier_registry.json')['ledger_duplicate_relationships'])

    def test_xray_regressions_and_no_double_rescaling(self):
        self.assertEqual(len(self.xray), 58)
        self.assertEqual(sum(r['availability'] == 'available' for r in self.xray.values()), 52)
        self.assertEqual(len({r['source_id'] for r in self.xray.values() if r['availability'] == 'available'}), 26)
        for mid, value in [('M03056', 5.86648e30), ('M03061', 6.77905e30), ('M06052', 8.48056e31)]:
            self.assertAlmostEqual(float(self.xray[mid]['at_adopted_value_erg_s']) / value, 1, places=5)
            self.assertEqual(self.xray[mid]['rescaling_status'], 'rescaled')
        for mid in ('M06053', 'M04492', 'M04493'):
            row = self.xray[mid]
            self.assertEqual(row['rescaling_status'], 'existing_retained')
            self.assertEqual(float(row['rescaling_factor']), 1)
            attr = 'limit' if row['censoring'] == 'upper_limit' else 'value'
            source_field = 'limit_value' if attr == 'limit' else 'value'
            self.assertEqual(float(row[f'at_adopted_{attr}_erg_s']), float(row[source_field]))
            self.assertEqual(row[f'{attr}_distance_only_upper_erg_s'], '')
        self.assertEqual(self.xray['M06052']['observation_group_id'], self.xray['M06053']['observation_group_id'])
        self.assertEqual(self.xray['M04490']['observation_group_id'], self.xray['M04492']['observation_group_id'])
        self.assertEqual(self.xray['M06586']['at_adopted_value_erg_s'], '')
        self.assertTrue(self.xray['M06586']['value'])
        self.assertTrue(self.xray['M04373']['at_adopted_model_limit_high_erg_s'])
        self.assertEqual(self.xray['M04373']['at_adopted_value_erg_s'], '')
        direct = index(read_csv(OUT / 'xray_direct_flux_routes.csv'), 'flux_measurement_id')
        self.assertEqual(direct['M04778']['observation_group_id'], self.xray['M04779']['observation_group_id'])
        self.assertEqual(direct['M04371']['value_erg_s'], '')
        self.assertTrue(direct['M04371']['limit_erg_s'])

    def test_core_relational_and_reference_integrity(self):
        core = index(read_csv(OUT / 'rawdog_systems_core.csv'), 'source_id')
        self.assertEqual(core.keys(), self.system.keys())
        self.assertTrue(30 <= len(next(iter(core.values()))) <= 50)
        self.assertEqual(sum(int(row['recorded_radio_observation_count']) for row in core.values()), 100)
        self.assertEqual(len(self.measurement), 7219)
        self.assertEqual(len(self.refs), 672)
        self.assertEqual(sum(int(row['ledger_measurement_count']) for row in core.values()), 7145)
        excluded = read_csv(BASELINE / 'rawdog_excluded_counterparts.csv')
        excluded_ids = {mid for row in excluded for mid in ids(row['measurement_ids'])}
        self.assertEqual(len(excluded_ids), 74)
        self.assertTrue({r['audit_source_id'] for r in excluded}.isdisjoint(core))
        self.assertTrue(excluded_ids.isdisjoint(row['measurement_id'] for row in self.xray.values()))
        for output in OUT.glob('*.csv'):
            for row in read_csv(output):
                self.assertIn(row['source_id'], core) if 'source_id' in row else None
                for field in ('reference_keys', 'distance_reference_keys', 'references', 'secondary_compilation_reference_keys'):
                    self.assertTrue(set(ids(row.get(field, ''))) <= self.refs.keys(), (output.name, field, row.get(field)))
        for rid, row in self.radio.items():
            inputs = ids(row['input_measurement_ids'])
            self.assertTrue(excluded_ids.isdisjoint(inputs), rid)
            for mid in inputs:
                self.assertEqual(self.measurement[mid]['source_id'], row['source_id'], rid)

    def test_programs_ledger_limits_and_withheld_reasons(self):
        programs = index(read_csv(OUT / 'observing_programs.csv'), 'program_id')
        links = index(read_csv(OUT / 'radio_survey_provenance.csv'), 'radio_record_id')
        self.assertEqual(links.keys(), self.radio.keys())
        for row in links.values():
            if row['program_id']:
                self.assertIn(row['program_id'], programs)
        self.assertEqual(links['M06021']['program_id'], 'coppejans_dwarf_novae')
        self.assertEqual(links['M06286']['program_id'], 'ridder_vlass')
        self.assertEqual(links['R0051']['program_id'], 'hewitt_thunderkat')
        self.assertEqual(links['M01987']['provenance_role'], 'secondary_republication')
        self.assertFalse(any(r['references'] == 'Ridder+23' and r['relationship'] == 'primary_observing_program'
                             for r in programs.values()))
        exclusions = read_csv(OUT / 'eligibility_report.csv')
        self.assertTrue(all(r['reason'] for r in exclusions))

    def test_schema_headers_keys_and_references(self):
        tables = read_json(PHASE_C / 'schema.json')['tables']
        self.assertEqual(set(tables), {path.name for path in OUT.glob('*.csv')})
        phase_b_schema = read_json(PHASE / 'schema.json')
        datasets = {name: read_csv(OUT / name) for name in tables}
        datasets.update({f'v1.0.4/{path.name}': read_csv(path)
                         for path in BASELINE.glob('rawdog_*.csv')})
        referenced_keys = {}

        def columns_for(name):
            spec = tables[name]
            parent = spec.get('inherits_columns')
            if parent and '#' in parent:
                inherited = dict.fromkeys(phase_b_schema['tables'][parent.rsplit('/', 1)[-1]]['columns'], {})
            else:
                inherited = columns_for(parent) if parent else {}
            return {**inherited, **spec.get('columns', {})}

        for name, spec in tables.items():
            rows = datasets[name]
            columns = columns_for(name)
            self.assertEqual(set(columns), rows[0].keys(), name)
            keys = [tuple(row[key] for key in spec['primary_key']) for row in rows]
            self.assertEqual(len(keys), len(set(keys)), name)
            self.assertTrue(all(all(key) for key in keys), name)
            for col, definition in columns.items():
                for row in rows:
                    value = row[col]
                    if not value:
                        self.assertTrue(definition.get('nullable', True), (name, col))
                        continue
                    if 'values' in definition:
                        self.assertIn(value, definition['values'], (name, col))
                    kind = definition.get('type')
                    if kind == 'number':
                        float(value)
                    if kind == 'integer':
                        int(value)
                    if kind == 'boolean':
                        self.assertIn(value, ('True', 'False'), (name, col))
                    link = definition.get('references')
                    if link:
                        target, column, *multiple = link
                        if (target, column) not in referenced_keys:
                            referenced_keys[target, column] = {r[column] for r in datasets[target]}
                        values = ids(value) if multiple else [value]
                        self.assertTrue(set(values) <= referenced_keys[target, column], (name, col, value))

    def test_frozen_xray_and_deterministic_output(self):
        self.assertEqual((OUT / 'xray_measurements.csv').read_bytes(), (PHASE_B / 'xray_measurements.csv').read_bytes())
        for name, value in products().items():
            self.assertEqual((OUT / name).read_bytes(), value, name)
        with TemporaryDirectory(prefix='rawdog-phase-c-') as dest:
            subprocess.run([sys.executable, str(ROOT / 'scripts/build_phase_c.py'), '--output', dest],
                           check=True, capture_output=True)
            for file in OUT.iterdir():
                self.assertEqual(file.read_bytes(), (Path(dest) / file.name).read_bytes(), file.name)


if __name__ == '__main__':
    unittest.main(verbosity=2)

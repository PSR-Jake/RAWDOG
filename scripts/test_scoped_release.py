#!/usr/bin/env python3
"""Verify scoped DR2 interpretations and the separated Barrett input."""
import csv
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from phase_b import barrett, dr2
from phase_b.common import BASELINE, PHASE, ROOT, index, read_csv, read_json
from phase_c.build import PHASE_C
from phase_c.distances import distance_evidence

DISTANCE_OUTPUT = PHASE_C / 'generated'
WEBSITE = ROOT / 'assets/phase-d-v1'
MODE_IDS = {'M00604', 'M00716', 'M00857', 'M00940', 'M02229', 'M03546', 'M03661'}


class DR2Provenance(unittest.TestCase):
    def test_corrected_distance_contract(self):
        original = index(read_csv(BASELINE / 'rawdog_measurements.csv'), 'measurement_id')
        current = index(read_csv(DISTANCE_OUTPUT / 'distance_evidence.csv'), 'distance_measurement_id')
        corrected = dr2.provenance()
        self.assertEqual(set(corrected), MODE_IDS | {'M02230', 'M04047'})
        self.assertTrue(original['M00857']['source_membership'].startswith('Excluded'))
        self.assertNotIn('M00857', current)
        self.assertNotIn('M02230', current)
        self.assertEqual(original['M02230']['value_numeric'], '661.7973')
        for mid in sorted((MODE_IDS - {'M00857'}) | {'M04047', 'M03411'}):
            previous = distance_evidence(original[mid])
            after = current[mid]
            self.assertEqual(after['distance_status'], 'alternative_evidence')
            self.assertEqual({key: value for key, value in after.items() if key != 'distance_status'},
                             {key: '' if value is None else str(value) for key, value in
                              {**previous, **corrected.get(mid, {})}.items()})
            if mid in MODE_IDS:
                self.assertEqual(after['distance_uncertainty_representation'], 'highest_density_interval')
                self.assertIn('Posterior mode and 68% highest-density interval', after['distance_uncertainty_convention'])
                self.assertIn('r_est, r_lo, r_hi (result_flag=1)', after['distance_evidence_location'])
        self.assertEqual(current['M04047']['distance_kind'], 'literature_quoted')
        self.assertEqual(current['M04047']['distance_uncertainty_convention'],
                         original['M04047']['uncertainty_convention'])
        self.assertEqual(current['M03411']['distance_reference_keys'], 'Bruch+19_TTAri')

    def test_applied_history_and_website(self):
        original = index(read_csv(BASELINE / 'rawdog_measurements.csv'), 'measurement_id')
        register = index(read_csv(PHASE / 'generated/correction_register.csv'), 'record_id')
        self.assertEqual({row['record_id']: row for row in dr2.corrections(original)},
                         {key: register[key] for key in dr2.provenance()})
        website = read_json(WEBSITE / 'index.json')
        self.assertEqual(website['dr2_corrections'], {key: json.loads(register[key]['after'])['interpretation']
                         for key in dr2.provenance()})
        systems = index(website['systems'], 'source_name')
        for name, mid in [('Her 1', 'M02230'), ('Hya 1', 'M00857'), ('V1084 Her', 'M04047')]:
            data = read_json(WEBSITE / 'sources' / (systems[name]['token'] + '.json'))
            self.assertIn(mid, {r['record_id'] for r in data['corrections']})
            if mid != 'M04047':
                self.assertNotIn(mid, {r['distance_measurement_id'] for r in data['distance_evidence']})
        self.assertIn('r_len', register['M02230']['after'])
        self.assertIn('Excluded counterpart', register['M00857']['after'])

    def test_reviewed_products(self):
        hashes = read_json(ROOT / 'release/1.1.0/reviewed-scientific-sha256.json')
        for file, expected in hashes['files'].items():
            self.assertEqual(sha256((ROOT / file).read_bytes()).hexdigest(), expected, file)
        adopted = read_csv(DISTANCE_OUTPUT / 'adopted_distances.csv')
        self.assertEqual(sum(bool(row['distance_pc']) for row in adopted), 51)
        self.assertEqual(canonical_adopted_hash(adopted), hashes['adopted_distances_without_alternative_count'])
        her1 = index(adopted, 'source_name')['Her 1']
        self.assertEqual((her1['distance_measurement_id'], her1['alternative_distance_count']), ('M02227', '3'))


def canonical_adopted_hash(rows):
    from phase_b.common import csv_bytes
    return sha256(csv_bytes([{key: value for key, value in row.items() if key != 'alternative_distance_count'}
                             for row in rows])).hexdigest()


class SeparatedBarrettInput(unittest.TestCase):
    def test_packaged_records_remain_and_fixture_is_external(self):
        self.assertFalse((PHASE / 'barrett_table1.csv').exists())
        ledger = read_csv(BASELINE / 'rawdog_measurements.csv')
        self.assertEqual(sum(r['reference_key'] == 'Barrett+20' for r in ledger), 350)
        normalized = read_csv(PHASE / 'generated/radio_measurements.csv')
        with_statistic = [r for r in normalized if r['publication_evidence_reference_key'] == 'Barrett+20'
                          and r['record_origin'] == 'observation_summary']
        self.assertEqual(len(with_statistic), 44)
        self.assertTrue(all(r['publication_significance'] and r['publication_evidence_location']
                            for r in with_statistic))

    def test_reject_input_with_invalid_header_or_checksum(self):
        with TemporaryDirectory() as directory:
            sample = Path(directory) / 'input.csv'
            sample.write_text('observation_id,unknown\nR0001,x\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'columns'):
                barrett.load(sample)
            with sample.open('w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(barrett.COLUMNS)
                writer.writerow(('R0001', 'example', '15A', 'K', '1', '1', '1'))
            with self.assertRaisesRegex(ValueError, 'checksum'):
                barrett.load(sample)


if __name__ == '__main__':
    unittest.main()

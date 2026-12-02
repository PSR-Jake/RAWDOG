"""Assemble versioned Phase C views from the Phase B layer and frozen catalog."""
from collections import Counter
from hashlib import sha256
import json

from phase_b.common import BASELINE, PHASE, ROOT, csv_bytes, index, read_csv, read_json

from . import core, distances, radio, surveys, xray

PHASE_C = ROOT / 'data/phase-c-v1'
PHASE_B = PHASE / 'generated'


def json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + '\n').encode()


def source_count(rows):
    return len({row['source_id'] for row in rows})


def statistics(preferred, radio_rows, alternatives, images, xray_rows, systems, program_links):
    eligible = [r for r in radio_rows if r['eligibility_status'] == 'eligible']
    representatives = [r for r in eligible if r['recommended_group_representative']]
    absolute = [r for r in eligible if r['distance_role'] == 'preferred']
    relative = [r for r in eligible if r['distance_role'] == 'reference_normalization_only']
    programs = [row for row in program_links if row['program_id']]
    return {
        'systems': len(systems), 'core_columns': len(systems[0]),
        'preferred_distances': sum(r['distance_pc'] is not None for r in preferred.values()),
        'without_preferred_distances': sum(r['distance_pc'] is None for r in preferred.values()),
        'radio_records': len(radio_rows), 'eligible_spectral': len(eligible),
        'eligible_frequency_scaled': sum(r['frequency_scaled_status'] == 'available' for r in eligible),
        'radio_absolute_records': len(absolute), 'radio_reference_normalized_records': len(relative),
        'systems_with_absolute_radio_luminosities': source_count(absolute),
        'systems_with_reference_normalized_radio_only': source_count(relative),
        'eligible_radio_context_groups': len({r['observation_group_id'] for r in eligible}),
        'eligible_radio_equivalence_groups': len({r['equivalence_group_id'] for r in eligible}),
        'recommended_radio_representatives': len(representatives),
        'systems_with_recommended_representatives': source_count(representatives),
        'radio_emission_categories': dict(Counter(r['emission_category'] for r in eligible)),
        'radio_statuses': dict(Counter(r['eligibility_status'] for r in radio_rows)),
        'radio_noneligible_reasons': dict(Counter(r['eligibility_reason'] for r in radio_rows if r['eligibility_reason'])),
        'radio_uncertainty_statuses': dict(Counter(r['uncertainty_status'] for r in eligible)),
        'radio_incomplete_uncertainty': sum('incomplete' in r['uncertainty_status'] or
                                           'missing_distance' in r['uncertainty_status'] for r in eligible),
        'radio_upper_limits_eligible': sum(r['censoring'] == 'upper_limit' for r in eligible),
        'radio_lower_limits_eligible': sum(r['censoring'] == 'lower_limit' for r in eligible),
        'radio_alternative_distance_rows': len(alternatives),
        'radio_image_decisions': dict(Counter(r['conversion_status'] for r in images)),
        'xray_records': len(xray_rows), 'xray_available': sum(r['availability'] == 'available' for r in xray_rows),
        'xray_systems_available': source_count(r for r in xray_rows if r['availability'] == 'available'),
        'xray_statuses': dict(Counter(r['rescaling_status'] for r in xray_rows)),
        'xray_uncertainty_statuses': dict(Counter(r['uncertainty_status'] for r in xray_rows)),
        'xray_incomplete_or_undecomposed_uncertainty': sum(r['uncertainty_status'] in (
            'incomplete_uncertainty', 'published_error_decomposition_unavailable') for r in xray_rows),
        'xray_original_upper_limit_records': sum(r['censoring'] == 'upper_limit' for r in xray_rows),
        'xray_upper_limits_at_adopted_distance': sum(r['conditional_at_adopted_distance'] and
                                                    r['censoring'] == 'upper_limit' for r in xray_rows),
        'program_linked_radio_records': len(programs),
        'program_linked_original_radio_observations': sum(r['radio_record_id'][:1] == 'R' and
                                                          ':' not in r['radio_record_id'] for r in programs),
        'program_linked_systems': source_count(programs),
    }


def products():
    sources = read_csv(BASELINE / 'rawdog_source_summary.csv')
    member = {r['source_id'] for r in sources}
    ledger = [r for r in read_csv(BASELINE / 'rawdog_measurements.csv') if r['source_id'] in member]
    measurements = index(ledger, 'measurement_id')
    cmd = index(read_csv(BASELINE / 'cmd_plot_input.csv'), 'source_id')
    coordinates = read_csv(PHASE_B / 'coordinates.csv')
    xray_b = read_csv(PHASE_B / 'xray_measurements.csv')
    radio_b = read_csv(PHASE_B / 'radio_measurements.csv')
    pol = read_csv(PHASE_B / 'polarization_measurements.csv')
    preferred, evidence = distances.products(sources, ledger, cmd)
    radio_rows, alternatives, images, relationships = radio.products(
        radio_b, measurements, preferred, evidence, read_json(PHASE_C / 'image_policy.json'))
    xray_rows = xray.products(xray_b, preferred, measurements, read_json(PHASE_C / 'xray_policy.json'))
    for sid, update in read_json(PHASE_C / 'classification_updates.json').items():
        source = next(row for row in sources if row['source_id'] == sid)
        for field in ('catalog_class_code', 'classification_labels', 'magnetic_subclass_or_status'):
            source[field] = update[field]
    systems, aliases = core.products(sources, preferred, coordinates, radio_rows, xray_rows, pol, ledger)
    programs, links = surveys.products(radio_rows, index(radio_rows, 'radio_record_id'),
                                       measurements, read_json(PHASE_C / 'survey_programs.json'))
    radio_columns = dict.fromkeys(key for row in (*radio_rows, *alternatives) for key in row
                                  if key != 'default_product_id')
    # Use the same column contract across the full and subset views, regardless of
    # which numerical shapes happen to be represented in a particular subset.
    radio_rows = [{**radio_columns, **row} for row in radio_rows]
    alternatives = [{**radio_columns, **row} for row in alternatives]
    eligible = [row for row in radio_rows if row['recommended_group_representative']]
    exclusions = [{'domain': 'radio', 'source_id': r['source_id'], 'input_id': r['radio_record_id'],
                   'status': r['eligibility_status'], 'reason': r['eligibility_reason']}
                  for r in radio_rows if r['eligibility_status'] != 'eligible']
    exclusions.extend({'domain': 'radio_frequency_scaled', 'source_id': r['source_id'],
                       'input_id': r['radio_record_id'], 'status': 'withheld', 'reason': r['frequency_scaled_status']}
                      for r in radio_rows if r['frequency_scaled_status'] == 'reference_frequency_unavailable')
    exclusions.extend({'domain': 'xray_rescaling', 'source_id': r['source_id'], 'input_id': r['measurement_id'],
                       'status': r['rescaling_status'], 'reason': r['withheld_reason']}
                      for r in xray_rows if r['withheld_reason'])
    exclusions.extend({'domain': 'radio_default_analysis', 'source_id': r['source_id'], 'input_id': r['radio_record_id'],
                       'status': 'not_selected',
                       'reason': r['time_qualification'] or (
                           r['independence_status'] if r['relationship_role'] != 'measurement' else
                           'other_group_representative_or_unresolved_epoch')}
                      for r in radio_rows if r['eligibility_status'] == 'eligible' and not r['recommended_group_representative'])
    csvs = {
        'adopted_distances.csv': list(preferred.values()),
        'distance_evidence.csv': list(evidence.values()),
        'radio_luminosities.csv': radio_rows,
        'radio_alternative_distances.csv': alternatives,
        'radio_analysis_sample.csv': eligible,
        'radio_image_brightness.csv': images,
        'radio_measurement_relationships.csv': relationships,
        'xray_luminosities.csv': xray_rows,
        'xray_direct_flux_routes.csv': list(xray.direct_flux_routes(xray_rows, measurements, preferred)),
        'rawdog_systems_core.csv': systems,
        'source_aliases.csv': aliases,
        'observing_programs.csv': programs,
        'radio_survey_provenance.csv': links,
        'eligibility_report.csv': exclusions,
    }
    files = {name: csv_bytes(rows) for name, rows in csvs.items()}
    files['xray_measurements.csv'] = (PHASE_B / 'xray_measurements.csv').read_bytes()
    files['aru_ma_setup_duplicate_relationships.json'] = json_bytes(
        read_json(PHASE / 'identifier_registry.json')['ledger_duplicate_relationships'])
    files['statistics.json'] = json_bytes(statistics(
        preferred, radio_rows, alternatives, images, xray_rows, systems, links))
    files['SHA256SUMS.txt'] = ''.join(
        f'{sha256(value).hexdigest()}  {name}\n' for name, value in sorted(files.items())).encode()
    return files

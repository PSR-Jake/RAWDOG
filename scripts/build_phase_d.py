#!/usr/bin/env python3
"""Build versioned browser projections from the frozen ledger and Phases B–C."""
import argparse
import json
import re
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from phase_b import dr2
from phase_b.common import BASELINE, PHASE, ROOT, csv_bytes, ids, index, read_csv, read_json
from phase_c.build import PHASE_C

OUTPUT = ROOT / 'assets/phase-d-v1'
CORE_FIELDS = '''
source_id source_name gaia_dr3_id classification_labels magnetic_subclass_or_status white_dwarf_host_confidence
ra_deg dec_deg coordinate_frame coordinate_equinox coordinate_epoch preferred_distance_pc distance_lower_pc
distance_upper_pc distance_status distance_method distance_uncertainty_representation preferred_orbital_period_h
preferred_wd_spin_period_s preferred_ip_beat_period_s preferred_spin_orbit_beat_period_s
preferred_radio_recurrence_period_s orbital_period_provenance wd_spin_period_provenance
preferred_wd_mean_photospheric_field_mg preferred_wd_polar_field_mg preferred_wd_local_emission_region_field_mg
preferred_radio_emission_region_field_gauss has_radio_data has_xray_data has_absolute_radio_luminosity
has_radio_upper_limit recorded_radio_observation_count
'''
RADIO_FIELDS = '''
source_id product_id radio_record_id observation_id observable statistic scope publication_detection_status
rawdog_evidence_class reference_keys primary_reference_key censoring epoch_text time_iso time_qualification
frequency_ghz frequency_reference_type frequency_low_ghz frequency_high_ghz frequency_bounds_type
emission_category eligibility_status eligibility_reason recommended_group_representative distance_role
flux_value_ujy flux_range_low_ujy flux_range_high_ujy flux_limit_ujy
'''
POL_FIELDS = '''
source_id record_id observable waveband stokes_or_correlation handedness sign_representation
value range_low range_high limit_value unit censoring availability reference_keys
frequency_reference_ghz frequency_low_ghz frequency_high_ghz frequency_original_text
original_value original_error_plus original_unit original_text original_epoch_or_state
'''
XRAY_FIELDS = '''
source_id product_id measurement_id original_representation original_value original_unit original_text
original_lower_bound original_upper_bound original_limit_type original_epoch_or_state
availability value range_low range_high limit_value censoring unit record_kind energy_type
energy_low_kev energy_high_kev spectral_model component absorption_convention published_distance_pc
normalization_distance_pc existing_distance_input_pc preferred_distance_pc rescaling_status withheld_reason
reference_keys emission_state derivation_route
'''
DIRECT_FIELDS = '''
source_id product_id flux_measurement_id related_luminosity_measurement_id epoch_or_state energy_low_kev
energy_high_kev spectral_model censoring distance_pc value_erg_s limit_erg_s reference_keys
absorption_convention absorption_evidence
'''


def group_by(rows, key):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row[key]].append(row)
    return grouped


def project(row, keys):
    return {key: row[key] for key in keys.split() if row.get(key, '') != ''}


def quantities(row, prefixes):
    return {key: value for key, value in row.items()
            if value != '' and key.startswith(prefixes)
            and 'distance_only' not in key and 'error' not in key}


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n').encode()


def distance_display_method(row):
    method = row['distance_method'].lower()
    if 'sed fit' in method:
        return 'model_dependent_sed'
    if 'parallax posterior' in method:
        return 'geometric_posterior'
    return row['distance_kind']


def direct_route(row):
    # The Phase C route's own model description carries the checked flux convention.
    # Never take the convention from the associated luminosity or another model.
    unabsorbed = row['spectral_model'].startswith('unabsorbed ')
    return {**row, 'absorption_convention': 'unabsorbed' if unabsorbed else 'unknown',
            'absorption_evidence': row['evidence_location'] if unabsorbed else ''}


def askap_j1448_xray(ledger):
    review = read_json(ROOT / 'data/phase-d-v1/askap_j1448_xray.json')
    source_id = review['source_id']

    def ledger_values(measurement_id, parameter):
        row = ledger[measurement_id]
        if row['source_id'] != source_id or row['parameter'] != parameter:
            raise ValueError(f'Unexpected evidence row {measurement_id}')
        return {**project(row, 'measurement_id error_minus error_plus reference_key'),
                'value': row['value_numeric']}

    swift, xmm = review['published_count_rates']
    rows = [swift, {**xmm, **ledger_values(xmm['measurement_id'], 'xray_count_rate'), 'unit': 'count s⁻¹'}]
    for measurement_id in review['model_flux_measurement_ids']:
        model, absorption = ledger[measurement_id]['method'].rsplit(' ', 1)
        rows.append({
            **ledger_values(measurement_id, 'xray_model_flux'),
            'quantity': 'Model flux', 'unit': 'erg cm⁻² s⁻¹', 'instrument': xmm['instrument'],
            'epoch': xmm['epoch'], 'observation_id': xmm['observation_id'],
            'energy_band': 'Unspecified', 'context': model.removeprefix('XSPEC '),
            'absorption': absorption, 'evidence_location': 'Table 4',
        })
    rows.append(review['published_normalization'])
    return source_id, [{'source_id': source_id, **row} for row in rows]


def products():
    b = PHASE / 'generated'
    c = PHASE_C / 'generated'
    core = read_csv(c / 'rawdog_systems_core.csv')
    systems = index(core, 'source_id')
    supplemental_aliases = read_csv(ROOT / 'data/phase-d-v1/search_aliases.csv')
    aliases = group_by(read_csv(c / 'source_aliases.csv') + supplemental_aliases, 'source_id')
    if aliases.keys() - systems.keys():
        raise ValueError('A search alias references a non-member')
    published = index(read_csv(c / 'adopted_distances.csv'), 'source_id')
    distance = group_by(read_csv(c / 'distance_evidence.csv'), 'source_id')
    radio = read_csv(c / 'radio_luminosities.csv')
    pol = read_csv(b / 'polarization_measurements.csv')
    xray = read_csv(c / 'xray_luminosities.csv')
    direct = [direct_route(r) for r in read_csv(c / 'xray_direct_flux_routes.csv')]
    images = index(read_csv(c / 'radio_image_brightness.csv'), 'radio_record_id')
    normalized = index(read_csv(b / 'radio_measurements.csv'), 'record_id')
    survey = index(read_csv(c / 'radio_survey_provenance.csv'), 'radio_record_id')
    programs = read_csv(c / 'observing_programs.csv')
    pol_input = group_by(pol, 'measurement_id')
    pol_by_record = index(pol, 'record_id')
    links = {
        row['radio_record_id']: [p['record_id'] for mid in ids(row['input_measurement_ids'])
                                 for p in pol_input[mid] if p['source_id'] == row['source_id']]
        for row in radio
    }
    observations = index(read_csv(b / 'radio_observations_preview.csv'), 'observation_id')
    ledger = index(read_csv(BASELINE / 'rawdog_measurements.csv'), 'measurement_id')
    xray_evidence_source, xray_evidence = askap_j1448_xray(ledger)
    publication_corrections = group_by(
        read_json(ROOT / 'data/phase-d-v1/publication_corrections.json'), 'source_id')
    if publication_corrections.keys() - systems.keys():
        raise ValueError('A publication correction references a non-member')
    for sid, entries in publication_corrections.items():
        for entry in entries:
            for note in entry['notes']:
                cited_ids = set(note['record_ids'])
                if not set(note.get('superseded_record_ids', ())) <= cited_ids:
                    raise ValueError('Superseded records must be included in the correction note')
                if any(ledger[mid]['source_id'] != sid for mid in cited_ids):
                    raise ValueError(f'Cross-source publication correction for {sid}')
    corrections = read_csv(b / 'correction_register.csv')
    dr2_ids = dr2.provenance()
    excluded_members = {row['audit_source_id']: row['related_member_source_id']
                        for row in read_csv(BASELINE / 'rawdog_excluded_counterparts.csv')}
    reviewed_distances = group_by(
        [{'source_id': excluded_members.get(ledger[row['record_id']]['source_id'],
                                             ledger[row['record_id']]['source_id']),
          'record_id': row['record_id']}
         for row in corrections if row['record_id'] in dr2_ids], 'source_id')
    issues = read_csv(b / 'review_register.csv')
    coordinates = read_csv(b / 'coordinates.csv')
    c_eligibility = read_csv(c / 'eligibility_report.csv')
    legacy_systems = read_json(ROOT / 'assets/catalog.json')['systems']
    legacy_by_id = {row['summary']['source_id']: row for row in legacy_systems}
    tokens = {sid: row['token'] for sid, row in legacy_by_id.items()}
    if systems.keys() != tokens.keys() or len(set(tokens.values())) != len(systems):
        raise ValueError('Catalog and provenance tokens must identify the same systems')
    baseline_by_id = index(read_csv(BASELINE / 'rawdog_source_summary.csv'), 'source_id')
    supplemental_evidence = defaultdict(list, read_json(ROOT / 'data/phase-d-v1/supplemental_evidence.json'))
    if supplemental_evidence.keys() - systems.keys():
        raise ValueError('Supplemental evidence references a non-member')
    overrides = read_json(PHASE_C / 'curation_overrides.json')
    for sid in overrides.get('field_removals', {}).get('preferred_radio_emission_region_field_gauss', []):
        b_gauss = baseline_by_id[sid].get('preferred_radio_emission_region_field_gauss', '')
        if b_gauss:
            supplemental_evidence[sid].append({
                'category': 'Conditional ECM B-field',
                'title': f'Frequency-derived radio-region field ({b_gauss} G, evidence-only)',
                'summary': (
                    f'Withheld from preferred core scalars: {b_gauss} G is inferred from the observing '
                    'frequency under an assumed fundamental electron-cyclotron maser harmonic (ν ≈ 2.8 MHz G⁻¹ × n B, n = 1), '
                    'not an independent direct surface field measurement.'
                ),
                'citation': 'Barrett et al. (2020)',
                'url': 'https://doi.org/10.1016/j.asr.2020.04.007',
            })
    refs = read_json(ROOT / 'assets/reference_links.json')['references']
    if any(row['reference_key'] not in refs for row in supplemental_aliases):
        raise ValueError('Unknown search alias reference')
    result = {
        'index.json': json_bytes({
            'schema_version': '1.0.0',
            'systems': [{
                **project(row, CORE_FIELDS),
                'token': tokens[row['source_id']],
                'aliases': [a['alias'] for a in aliases[row['source_id']]],
                'distance_kind': published[row['source_id']]['distance_kind'],
                'distance_display_method': distance_display_method(published[row['source_id']]),
                'distance_uncertainty_convention': published[row['source_id']]['distance_uncertainty_convention'],
                'radio_labels': legacy_by_id[row['source_id']].get('radio_labels', []),
                'sky': {'display_group': legacy_by_id[row['source_id']]['sky']['display_group']}
                if legacy_by_id[row['source_id']].get('sky') else None,
                'cmd': {'included': legacy_by_id[row['source_id']]['cmd']['included']}
                if legacy_by_id[row['source_id']].get('cmd') else None,
                'legacy_reference_keys': legacy_by_id[row['source_id']].get('summary', {}).get('source_reference_keys', ''),
            } for row in core],
            'programs': {row['program_id']: row for row in programs},
            'references': {key: val['url'] for key, val in refs.items()},
            'statistics': read_json(c / 'statistics.json'),
            'dr2_corrections': {row['record_id']: json.loads(row['after'])['interpretation'] for row in corrections
                                if row['record_id'] in dr2_ids},
        }),
        'radio.json': json_bytes([
            {**project(row, RADIO_FIELDS), **quantities(row, ('lnu_', 'nu_lnu_')),
             'image': project(
                 images.get(row['radio_record_id'], {}), 'conversion_status image_unit image_value_ujy_beam '
                                                 'image_range_low_ujy_beam image_range_high_ujy_beam image_limit_ujy_beam'),
             'program_id': survey[row['radio_record_id']]['program_id'],
             'polarization_kinds': sorted({pol_by_record[mid]['observable'] for mid in links[row['radio_record_id']]}),
             'unit': normalized.get(row['radio_record_id'], {}).get('unit', ''),
             **project(normalized.get(row['radio_record_id'], {}),
                       'value range_low range_high limit_value frequency_nominal_bandwidth_ghz frequency_original_text'),
            } for row in radio]),
        'polarization.json': json_bytes([project(row, POL_FIELDS) for row in pol]),
        'xray.json': json_bytes([{**project(row, XRAY_FIELDS), **quantities(row, ('at_adopted_',))} for row in xray]),
        'xray-direct.json': json_bytes([project(row, DIRECT_FIELDS) for row in direct]),
        'xray_direct_flux_view.csv': csv_bytes(direct),
        'askap_j1448_xray_measurements.csv': csv_bytes(xray_evidence),
    }
    grouped = {name: group_by(rows, 'source_id') for name, rows in {
        'radio': radio, 'polarization': pol, 'xray': xray, 'direct': direct,
        'review': issues, 'coordinates': coordinates, 'eligibility': c_eligibility,
        'alternatives': read_csv(c / 'radio_alternative_distances.csv'),
    }.items()}
    for sid, token in tokens.items():
        bundle = {name: groups[sid] for name, groups in grouped.items()}
        bundle['adopted_distance'] = published[sid]
        if sid in publication_corrections:
            bundle['publication_corrections'] = publication_corrections[sid]
        if sid in supplemental_evidence:
            bundle['supplemental_evidence'] = supplemental_evidence[sid]
        if sid == xray_evidence_source:
            bundle['xray_evidence'] = xray_evidence
        bundle['search_alias_provenance'] = [r for r in supplemental_aliases if r['source_id'] == sid]
        bundle['distance_evidence'] = distance[sid]
        bundle['radio_normalized'] = {r['radio_record_id']: normalized[r['radio_record_id']] for r in bundle['radio']
                                      if r['radio_record_id'] in normalized}
        bundle['image'] = {r['radio_record_id']: images[r['radio_record_id']] for r in bundle['radio']
                           if r['radio_record_id'] in images}
        bundle['survey'] = {r['radio_record_id']: survey[r['radio_record_id']] for r in bundle['radio']}
        bundle['polarization_links'] = {r['radio_record_id']: links[r['radio_record_id']] for r in bundle['radio']
                                        if links[r['radio_record_id']]}
        known_ids = {r['radio_record_id'] for r in bundle['radio']}
        for row in bundle['radio']:
            rids = ids(row['input_measurement_ids'])
            if any(ledger[mid]['source_id'] != sid for mid in rids):
                raise ValueError(f'Cross-source measurement relationship for {sid}')
            if row['observation_id'] and observations[row['observation_id']]['source_id'] != sid:
                raise ValueError(f'Mismatched historical observation for {sid}')
            known_ids.update(rids)
            known_ids.add(row['observation_id'])
        known_ids.update(r['measurement_id'] for r in bundle['xray'])
        known_ids.update(row['record_id'] for row in reviewed_distances[sid])
        bundle['corrections'] = [r for r in corrections if set(re.findall(r'[MR]\d{4,5}', r['record_id'])) & known_ids
                                 or r['record_id'] == sid]
        result[f'sources/{token}.json'] = json_bytes(bundle)
    result['SHA256SUMS.txt'] = ''.join(f'{sha256(value).hexdigest()}  {path}\n'
                                     for path, value in sorted(result.items())).encode()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    output = args.output.resolve()
    if output.is_relative_to(ROOT) and output != OUTPUT:
        parser.error('Use the versioned website directory or an isolated output path outside the repository.')
    files = products()
    if args.check:
        actual = {path.relative_to(output).as_posix() for path in output.rglob('*') if path.is_file()}
        diff = actual.symmetric_difference(files)
        diff.update(name for name in actual.intersection(files) if (output / name).read_bytes() != files[name])
        if diff:
            parser.error('stale, missing or unexpected products: ' + ', '.join(sorted(diff)))
    else:
        for name, contents in files.items():
            path = output / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(contents)
    print(f'{"Verified" if args.check else "Generated"} {len(files)} Phase D website products')


if __name__ == '__main__':
    main()

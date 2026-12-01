"""Assemble the development tables and their legacy-compatible preview projection."""
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
import json
import re

from emission_inputs import luminosity_record
from . import barrett, dr2
from .common import BASELINE, PHASE, SCHEMA_VERSION, csv_bytes, ids, index, read_csv, read_json
from .integrity import coordinate_records, review_register
from .observation_metadata import frequency_fields, ledger_frequency, observation_frequency, temporal_fields
from .polarization import polarization_records
from .radio import ilt_individual_pulses, ilt_snapshot, ledger_radio, observation_context, radio_summary
from .xray import development_display, normalize_xray

SUPERSEDED_CALENDAR = {
    'R0054': '2015-03-08', 'R0055': '2015-03-09',
    'R0057': '2015-12-04', 'R0058': '2015-12-03',
}


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n').encode()


def develop_observation(legacy, normalized, context):
    """Project targeted fixes onto the website's existing observation contract."""
    result = dict(legacy)
    oid = legacy['observation_id']
    if 'frequency' in context and 'center_ghz' in context['frequency']:
        result['radio_band_ghz_as_reported'] = normalized['frequency_nominal_center_ghz']
    if 'frequency' in context and 'low_ghz' in context['frequency']:
        result['radio_band_ghz_as_reported'] = '-'.join(
            normalized[k] for k in ('frequency_low_ghz', 'frequency_high_ghz')
        )
    if context.get('reference_key') == 'Hewitt+20':
        result['flux_method_and_state'] += (
            ' Nominal center 1.284 GHz; nominal bandwidth 856 MHz (Hewitt+20 §3).'
        )
    if context.get('observable') == 'image_peak_brightness' and not legacy['flux_quantity_kind'].startswith('Peak'):
        for key in ('flux_density_uJy', 'error_minus_uJy', 'error_plus_uJy', 'upper_limit_uJy',
                    'reported_range_lower_uJy', 'reported_range_upper_uJy'):
            result[key] = ''
        if normalized['censoring'] == 'upper_limit':
            result.update(flux_quantity_kind='Peak-brightness upper limit',
                          peak_brightness_upper_uJy=normalized['limit_value'],
                          reported_flux_text='< ' + str(Decimal(normalized['limit_value'])),
                          flux_uncertainty_convention=(
                              f"{normalized['limit_sigma']}-sigma imaging limit. Image RMS "
                              f"{normalized['image_rms_ujy_per_beam']} µJy beam⁻¹."
                          ))
        else:
            result.update(flux_quantity_kind='Peak-brightness measurement',
                          peak_brightness_uJy=normalized['value'],
                          peak_brightness_error_minus_uJy=normalized['adopted_error_minus'],
                          peak_brightness_error_plus_uJy=normalized['adopted_error_plus'])
        result['measurement_link_basis'] = normalized['qualification']
    if oid in SUPERSEDED_CALENDAR:
        utc_date = normalized['time_iso'][:10]
        orig_mjd = re.escape(normalized['time_mjd'].rstrip('0'))
        for key in ('flux_method_and_state', 'epoch_band_state_and_other_notes'):
            text = result[key].replace(SUPERSEDED_CALENDAR[oid], utc_date)
            text = re.sub(rf'(?<=MJD ){orig_mjd}0*\b', normalized['time_mjd'], text)
            text = text.replace('7.976–12.024 GHz', '7.976–12.022 GHz')
            if oid in ('R0054', 'R0055'):
                text = text.replace('during 2015 superoutburst', 'during the November 2014 superoutburst')
            result[key] = text
        if utc_date not in result['flux_method_and_state']:
            result['flux_method_and_state'] += ' Start ' + utc_date + ' UTC.'
    if oid == 'R0081':
        result['reported_flux_text'] = '22900 +/- 2300'
        result['flux_method_and_state'] = (
            'RACS-mid continuum Stokes I image peak, time- and frequency-averaged; '
            '2020-12-27; nominal center 1.365 GHz and reported bandwidth 288 MHz.'
        )
        result['epoch_band_state_and_other_notes'] = (
            'RACS-mid SBID 20398. Rose+26 Extended Data Table 1 reports 22.9 ± 2.3 mJy beam⁻¹.'
        )
    if oid == 'R0083':
        result.update(measurement_ids=normalized['measurement_ids'],
                      measurement_reference_keys='Coppejans+15',
                      flux_method_and_state='VLA C-band Stokes I image limit; ' + context['time_text'])
    if oid == 'R0074':
        result['epoch_band_state_and_other_notes'] = (
            'Russell+16 Table 1 reports 0.18 ± 0.02 mJy. Ridder+23 Table 4 reproduces '
            '180 ± 20 µJy with an asterisk. No numerical uncertainty increase is present.'
        )
    return result


def build_radio(observations, measurements, radio_spec, barrett_input):
    contexts = observation_context(radio_spec)
    pulses = radio_spec['pulse_data']['groups']
    published_barrett = barrett.load(barrett_input)
    if published_barrett.keys() != {r['observation_id'] for r in observations
                                     if r['radio_reference_keys'] == 'Barrett+20'}:
        raise ValueError('Barrett input does not cover the catalog observations')
    normalized, compat = [], []
    for original in observations:
        oid = original['observation_id']
        context = contexts.get(oid, {})
        pulse = pulses.get(oid)
        if oid == 'R0097':
            context = {**context, 'evidence_rationale': read_json(
                BASELINE / 'addition_notes.json'
            )['radio_label_basis']}
        if oid in published_barrett:
            evidence = published_barrett[oid]
            if original['radio_reference_keys'] != 'Barrett+20' or (
                original['flux_density_uJy'], original['error_plus_uJy']
            ) != (evidence['stokes_i_ujy'], evidence['stokes_i_error_ujy']):
                raise ValueError(f'Barrett Table 1 join no longer agrees for {oid}')
            statistic = evidence['reported_composite_statistic']
            context = {**context, 'publication': {
                'status': 'detection', 'significance': statistic.lstrip('>'),
                'significance_qualifier': '>' if statistic.startswith('>') else '=',
                'reference_key': 'Barrett+20',
                'location': '§3.1 and Table 1: ' + ' '.join(
                    evidence[key] for key in ('published_name_or_catalog_alias', 'semester', 'band')
                ),
            }}
        typed = radio_summary(original, measurements, context, pulses)
        time_text = context.get('time_text') or (
            typed['original_epoch_or_state'] or original['flux_method_and_state']
        )
        typed.update(observation_frequency(original, context, pulse))
        typed.update(temporal_fields(
            time_text, context.get('reference_key', original['radio_reference_keys']),
            context.get('location', typed['evidence_location']), start_mjd_utc=context.get('mjd_utc', ''),
            emission_state=context.get('emission_state', ''),
        ))
        if pulse:
            stamp = pulse['author_time_mjd']
            typed.update(time_original_text='toas.ecsv ToA ' + stamp, time_mjd=stamp,
                         time_mjd_precision_days=str(Decimal(1).scaleb(-len(stamp.partition('.')[2]))),
                         time_role='maximum_pulse_toa', time_reference_keys=radio_spec['pulse_data']['reference_key'],
                         time_evidence_location='toas.ecsv ObsID ' + pulse['author_observation_id'])
        if oid == 'R0078':
            typed.update(range_low_error='6000', range_high_error='10000')
        normalized.append(typed)
        compat.append(develop_observation(original, typed, context))

    ilt = ilt_snapshot(radio_spec['ilt_maximum'], measurements, index(normalized, 'record_id')['R0078'])
    original = measurements[ilt['measurement_id']]
    ilt.update(frequency_fields('0.120-0.168', original['reference_key'], original['location']))
    ilt.update(temporal_fields('2020-12-17', ilt['reference_keys'], ilt['evidence_location']))
    used = {mid for row in observations for mid in ids(row['measurement_ids'])}
    for ledger in measurements.values():
        if ledger['measurement_id'] in used or ledger['source_membership'] != 'Member':
            continue
        row = ledger_radio(ledger)
        if row:
            row.update(ledger_frequency(ledger))
            row.update(temporal_fields(ledger['epoch_or_state'], ledger['reference_key'], ledger['location']))
            normalized.append(row)
    normalized.append(ilt)
    for pulse in ilt_individual_pulses(radio_spec['ilt_pulses'], measurements):
        pulse.update(frequency_fields('0.120-0.168', pulse['reference_keys'], pulse['evidence_location']))
        normalized.append(pulse)
    return normalized, compat


def grouped(rows):
    result = defaultdict(list)
    for row in rows:
        result[row['source_id']].append(row)
    return result


def corrections(observations, development, xray, radio_spec, xray_spec):
    original = index(observations, 'observation_id')
    changed = []
    contexts = observation_context(radio_spec)
    for row in development:
        oid = row['observation_id']
        before = original[oid]
        fields = [field for field in row if row[field] != before[field]]
        if fields:
            context = contexts[oid]
            evidence_key = context.get('reference_key') or row['radio_reference_keys']
            changed.append({
                'record_id': oid, 'issue_nature': 'confirmed_scientific_or_ingestion_defect'
                if oid in SUPERSEDED_CALENDAR or oid in ('R0081', 'R0083') or (context.get('observable')
                and row['flux_quantity_kind'] != before['flux_quantity_kind']) or (
                    evidence_key == 'Hewitt+20' and before['radio_band_ghz_as_reported'] == '0.43-2.1'
                ) else 'documentation_or_usability',
                'before': json.dumps({k: before[k] for k in fields}, ensure_ascii=False),
                'after': json.dumps({k: row[k] for k in fields}, ensure_ascii=False),
                'reference_keys': evidence_key,
                'evidence_location': context.get('location', 'Russell+16 Table 1; Ridder+23 Table 4'),
                'rationale': context.get('rationale',
                    'The compilation asterisk is preserved, and the original and compiled numerical errors agree.'),
                'products': 'radio_measurements.csv; radio_observations_preview.csv; emission_evidence.json',
                'regression': 'test_phase_b.py:RadioCorrections',
            })
    for before, normalized, present in xray:
        mid = before['measurement_id']
        if mid not in xray_spec and present == before:
            continue
        affected = {
            k: normalized[k] for k in (
                'value', 'record_kind', 'censoring', 'limit_value', 'normalization_value',
                'normalization_limit_value', 'normalization_limit_low', 'normalization_limit_high',
                'range_low', 'range_high', 'energy_type', 'energy_low_kev', 'energy_high_kev',
                'spectral_model', 'published_distance_pc', 'existing_distance_input_pc', 'derivation_route',
            ) if normalized[k]
        }
        changed.append({
            'record_id': mid, 'issue_nature': 'confirmed_scientific_or_ingestion_defect'
            if mid in ('M06580', 'M06053') else 'documentation_or_usability',
            'before': json.dumps({k: before[k] for k in (
                'value_numeric', 'value_text', 'unit', 'band_label', 'distance_label'
            )}, ensure_ascii=False),
            'after': json.dumps({**affected, 'distance_label': present['distance_label']}, ensure_ascii=False),
            'reference_keys': before['reference_key'], 'evidence_location': before['location'],
            'rationale': normalized['review_note'] or (
                'Express original scalar, interval, limit or distance normalization explicitly with its input context.'
            ),
            'products': 'xray_measurements.csv; emission_evidence.json',
            'regression': 'test_phase_b.py:XrayCorrections',
        })
    return changed


def products(barrett_input):
    sources = read_csv(BASELINE / 'rawdog_source_summary.csv')
    observations = read_csv(BASELINE / 'rawdog_radio_observations.csv')
    ledger = read_csv(BASELINE / 'rawdog_measurements.csv')
    measurements = index(ledger, 'measurement_id')
    radio_spec = read_json(PHASE / 'radio_context.json')
    xray_spec = read_json(PHASE / 'xray_context.json')
    records, compat = build_radio(observations, measurements, radio_spec, barrett_input)
    member = {row['source_id'] for row in sources}
    radio_by_source = grouped(compat)
    flux_counts = grouped(row for row in ledger if row['public_property_group'] == 'X-ray flux')
    xray = []
    pol = []
    for row in ledger:
        if row['source_id'] not in member:
            continue
        pol.extend(polarization_records(row))
        if 'xray' in row['parameter'].lower() and 'luminosity' in row['parameter'].lower() and row['unit'] != 'dimensionless':
            display = luminosity_record(row)
            normalized = normalize_xray(row, display, xray_spec.get(row['measurement_id'], {}), measurements)
            xray.append((display, normalized, development_display(display, normalized)))
    xray_by_source = grouped(present for _, _, present in xray)
    emission = {
        'catalog_version': '1.0.4', 'schema_version': SCHEMA_VERSION, 'status': 'development_preview',
        'systems': [
            {'source_id': sid, 'radio': radio_by_source[sid], 'xray': xray_by_source[sid],
             'xray_flux_record_count': len(flux_counts[sid])}
            for sid in (row['source_id'] for row in sources)
        ],
    }
    issue_annotations = review_register(read_csv(BASELINE / 'rawdog_review_issues.csv'))
    correction_rows = corrections(observations, compat, xray, radio_spec, xray_spec)
    correction_rows.extend(dr2.corrections(measurements))
    normalized_by_id = index(records, 'record_id')
    issue_annotations.extend({
        'issue_id': 'PB-' + row['record_id'],
        'parameter': row['record_id'], 'public_status': 'Corrected or clarified in development',
        'issue_state': 'Development review', 'issue_nature': row['issue_nature'],
        'references': row['reference_keys'], 'needed_action': row['rationale'],
        'classification_basis': 'Source-backed correction register', 'source_id': source_id,
    } for row in correction_rows for source_id in [
        normalized_by_id[row['record_id']]['source_id']
        if row['record_id'].startswith('R') else measurements[row['record_id']]['source_id']
    ])
    files = {
        'radio_measurements.csv': csv_bytes(records),
        'polarization_measurements.csv': csv_bytes(pol),
        'xray_measurements.csv': csv_bytes([normalized for _, normalized, _ in xray]),
        'coordinates.csv': csv_bytes(list(coordinate_records(ledger))),
        'review_register.csv': csv_bytes(issue_annotations),
        'correction_register.csv': csv_bytes(correction_rows),
        'radio_observations_preview.csv': csv_bytes(compat),
        'emission_evidence.json': json_bytes(emission),
    }
    files['SHA256SUMS.txt'] = ''.join(
        f'{sha256(value).hexdigest()}  {name}\n' for name, value in sorted(files.items())
    ).encode()
    return files

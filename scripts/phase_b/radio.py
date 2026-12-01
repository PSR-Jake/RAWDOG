"""Normalize legacy radio summaries and selected, physical ledger measurements."""
import re
from decimal import Decimal

from .common import bound_kind, convert, flux_unit, ids, ledger_values, limit_sigma, report_number, source_fields

BARRETT_STATISTIC = 'Barrett+20 §3.1 composite of position offset, flux and polarized-flux terms'
REPORTED_OBSERVABLES = re.compile(
    r'(flux_density|radio_(?:flux|stokes_i)(?:_|$)|peak_(?:flux|brightness)|continuum_flux|fluence)'
)
SUPPLEMENTAL_EXCLUSIONS = re.compile(r'(error|rms|uncertainty|calibrat|spectral|noise|ratio|fluence_limit_status)')


def observation_context(spec):
    result = {}
    for group in spec['groups']:
        details = {key: value for key, value in group.items() if key != 'observation_ids'}
        for oid in group['observation_ids']:
            result[oid] = {**result.get(oid, {}), **details}
    for oid, details in spec['observations'].items():
        result[oid] = {**result.get(oid, {}), **details}
    return result


def measurement_scope(row, observable):
    parameter = row['parameter'].lower()
    how = row['method'].lower()
    if 'pulse_peak' in parameter:
        return 'individual_pulse_peak', 'pulse_snapshot'
    if 'burst_stokes_i' in parameter:
        return 'unspecified', 'individual_burst'
    if observable == 'image_peak_brightness':
        return 'image_peak', 'continuum_image' if 'continuum' in how else 'image'
    if 'integrated continuum' in how:
        return 'integrated_image_flux', 'continuum_image'
    if 'continuum image' in how or 'continuum stokes' in how:
        return 'unspecified', 'continuum_image'
    if 'mean flux density' in how:
        return 'mean', 'unspecified'
    return 'unspecified', 'unspecified'


def legacy_values(row):
    if row['is_upper_limit'] == 'true':
        return '', '', '', '', row['upper_limit_uJy']
    if row['flux_quantity_kind'].startswith('Peak-brightness'):
        return tuple(row[key] for key in (
            'peak_brightness_uJy', 'peak_brightness_error_minus_uJy', 'peak_brightness_error_plus_uJy',
            'peak_brightness_lower_uJy', 'peak_brightness_upper_uJy',
        ))
    return tuple(row[key] for key in (
        'flux_density_uJy', 'error_minus_uJy', 'error_plus_uJy',
        'reported_range_lower_uJy', 'reported_range_upper_uJy',
    ))


def radio_summary(row, measurements, context, pulses):
    oid = row['observation_id']
    legacy_ids = ids(row['measurement_ids'])
    supporting = context.get('supporting_measurement_ids', legacy_ids)
    original = measurements[context.get('primary_measurement_id', legacy_ids[0])]
    unit_info = flux_unit(original['unit'])
    kind = row['flux_quantity_kind']
    observable = context.get('observable', unit_info[0] if unit_info else 'unknown')
    statistic, scope = measurement_scope(original, observable)
    statistic = context.get('statistic', statistic)
    scope = context.get('scope', scope)
    is_limit = row['is_upper_limit'] == 'true'
    value, lower_error, upper_error, low, high = legacy_values(row)
    missing = kind == 'Missing'
    if missing:
        observable = 'unknown'
    unit = {'flux_density': 'uJy', 'image_peak_brightness': 'uJy beam-1'}.get(observable, '')
    has_original = 'supporting_measurement_ids' not in context
    original_values = source_fields(original) if has_original else {}
    if oid in pulses:
        statistic, scope = 'maximum_fitted_pulse_peak', 'pulse_ensemble'
        value = convert(pulses[oid]['author_value_jy'], Decimal(1000000))
    if oid == 'R0081':
        number = ledger_values(original, unit_info[2])
        value, lower_error, upper_error = (number[k] for k in ('value', 'error_minus', 'error_plus'))
    if oid == 'R0077':
        low = convert(original['lower_bound'], unit_info[2])
    if oid in ('R0077', 'R0078'):
        low, high = report_number(low), report_number(high)

    publication = context.get('publication', {})
    matched_paper = context.get('reference_key')
    if matched_paper in ('Coppejans+15', 'Hewitt+20') and not publication:
        publication = {
            'status': 'non_detection' if is_limit else 'detection',
            'reference_key': matched_paper, 'location': 'Table 3',
        }
    significance = publication.get('significance', '')
    evidence = row['radio_evidence_label']
    rationale = context.get('evidence_rationale', '')
    error_source = original['uncertainty_convention'] or row['flux_uncertainty_convention']
    standard_errors = ('', '')
    if unit_info and unit_info[1] == unit and has_original and value and original['value_numeric']:
        factor = unit_info[2]
        if Decimal(value) == Decimal(original['value_numeric']) * factor:
            standard_errors = tuple(convert(original[k], factor) for k in ('error_minus', 'error_plus'))
    ratio = ''
    if (
        observable == 'flux_density' and value and not is_limit and standard_errors[0]
        and standard_errors[0] == standard_errors[1] and Decimal(standard_errors[0]) > 0
        and 'range' not in error_source.lower()
    ):
        ratio = format(Decimal(value) / Decimal(standard_errors[0]), '.10g')
    compilation = context.get('compilation', {})
    inferred_sigma = ''
    if is_limit:
        inferred_sigma = '3' if matched_paper == 'Hewitt+20' else limit_sigma(
            original['limit_type'] + ' ' + row['flux_uncertainty_convention']
        )
    published = context.get('publication_quantity', {})
    if oid in pulses:
        published = {'value': pulses[oid]['author_value_jy'], 'unit': 'Jy'}
    source_location = context.get('location', original['location'])
    if publication.get('location') and is_limit:
        source_location = publication['location']
    error_representation = 'none'
    if lower_error or upper_error:
        error_representation = (
            'reported_range' if 'range' in error_source.lower() else
            'symmetric_error' if lower_error == upper_error else 'asymmetric_error'
        )
    return {
        'record_id': oid, 'record_origin': 'observation_summary', 'observation_id': oid,
        'source_id': row['source_id'], 'source_name': row['source_name'],
        'measurement_ids': '; '.join(supporting), 'legacy_measurement_ids': row['measurement_ids'],
        'measurement_link_kind': 'supporting_context' if not has_original else 'linked_evidence',
        'legacy_row_number': row['source_row_number'],
        'legacy_ingestion_batch': 'v1.0.4_gpm' if oid in pulses else (
            'v1.0.1_askap_j1448' if oid == 'R0097' else 'legacy_rc3'
        ),
        'observable': observable, 'statistic': statistic, 'scope': scope, 'unit': unit,
        'value': report_number(value), 'range_low': report_number(low) if not is_limit else '',
        'range_high': report_number(high) if not is_limit else '',
        'limit_value': report_number(high) if is_limit else '',
        'censoring': 'upper_limit' if is_limit else 'none',
        'availability': 'unavailable' if missing else 'available',
        'missing_reason': 'numeric_value_not_selected_or_reported' if missing else '',
        'approximate': str(bool(context.get('approximate'))).lower(),
        'time_resolution_s': context.get('resolution_s', ''),
        'event_count': pulses[oid]['count'] if oid in pulses else context.get('event_count', ''),
        'publication_detection_status': publication.get('status', 'unknown'),
        'detection_status': (
            'value_unavailable' if missing else 'censored' if is_limit else
            'marginal_reported_signal' if evidence == 'Marginal reported signal' else 'reported_value'
        ),
        'publication_significance': significance,
        'publication_significance_qualifier': publication.get('significance_qualifier', ''),
        'publication_significance_definition': BARRETT_STATISTIC if significance else '',
        'publication_evidence_reference_key': publication.get('reference_key', ''),
        'publication_evidence_location': publication.get('location', ''),
        'rawdog_evidence_class': evidence,
        'rawdog_evidence_rationale': rationale,
        'rawdog_evidence_rationale_status': (
            'documented_in_addition_notes' if rationale else 'historical_rationale_unresolved'
        ),
        'flux_to_uncertainty_ratio': ratio,
        'ratio_basis': 'same central value and scaled original scalar uncertainty' if ratio else '',
        'uncertainty_representation': error_representation,
        'uncertainty_basis': context.get('uncertainty_basis', 'original_convention'),
        'uncertainty_convention': error_source,
        'standardized_error_minus': standard_errors[0], 'standardized_error_plus': standard_errors[1],
        'adopted_error_minus': report_number(lower_error), 'adopted_error_plus': report_number(upper_error),
        'systematic_fraction_included': context.get('systematic_fraction_included', ''),
        'systematic_fraction_excluded': context.get('systematic_fraction_excluded', ''),
        'limit_sigma': context.get('limit_sigma', inferred_sigma),
        'image_rms_ujy_per_beam': context.get('rms_ujy_per_beam', ''),
        'image_rms_measurement_id': context.get('rms_measurement_id', ''),
        'compilation_reference_key': compilation.get('reference_key', ''),
        'compilation_evidence_location': compilation.get('location', ''),
        'compilation_floor_fraction': compilation.get('floor_fraction', ''),
        'compilation_numerical_inflation': compilation.get('numerical_inflation', ''),
        'publication_value': published.get('value', ''),
        'publication_unit': published.get('unit', ''),
        'publication_error_minus': published.get('error_minus', ''),
        'publication_error_plus': published.get('error_plus', ''),
        'original_value': original_values.get('original_value', ''),
        'original_unit': original_values.get('original_unit', 'uJy beam-1' if not has_original else ''),
        'original_error_minus': original_values.get('original_error_minus', ''),
        'original_error_plus': original_values.get('original_error_plus', ''),
        'original_lower_bound': original_values.get('original_lower_bound', ''),
        'original_upper_bound': original_values.get('original_upper_bound', high if not has_original else ''),
        'original_limit_type': original_values.get('original_limit_type', 'upper' if not has_original else ''),
        'original_text': original_values.get('original_text', ''),
        'original_epoch_or_state': original_values.get('original_epoch_or_state', ''),
        'legacy_reported_flux_text': row['reported_flux_text'],
        'legacy_frequency_text': row['radio_band_ghz_as_reported'],
        'legacy_epoch_and_method': row['flux_method_and_state'],
        'reference_keys': row['radio_reference_keys'], 'evidence_location': source_location,
        'qualification': context.get('rationale', original['assumption']),
    }


def ledger_radio(row):
    """Select numerical radio observables independently of display-only summary rows."""
    parameter = row['parameter'].lower()
    if (
        not REPORTED_OBSERVABLES.search(parameter)
        or SUPPLEMENTAL_EXCLUSIONS.search(parameter)
        or 'polariz' in parameter
        or re.search(r'(?:stokes_?|_stokes_)(?:rr|ll|[vqu])(?:_|$)', parameter)
    ):
        return None
    unit = flux_unit(row['unit'])
    if unit is None or not any(row[key] for key in ('value_numeric', 'upper_bound', 'lower_bound')):
        return None
    observable, symbol, factor = unit
    num = ledger_values(row, factor)
    censoring = bound_kind(row)
    if censoring == 'none' and 'upper_limit' in parameter:
        censoring = 'upper_limit'
    value = num['value'] if censoring == 'none' else ''
    low = num['lower_bound'] if censoring == 'none' else ''
    high = num['upper_bound'] if censoring == 'none' else ''
    limit = ''
    if censoring == 'upper_limit':
        limit = num['upper_bound'] or num['value']
    if censoring == 'lower_limit':
        limit = num['lower_bound'] or num['value']
    if not any((value, low, high, limit)):
        return None
    statistic, scope = measurement_scope(row, observable)
    return {
        **source_fields(row), 'record_id': row['measurement_id'], 'record_origin': 'evidence_ledger',
        'measurement_ids': row['measurement_id'], 'measurement_link_kind': 'direct_ledger_record',
        'source_name': row['source_name'], 'observable': observable, 'unit': symbol,
        'scope': scope, 'statistic': statistic,
        'value': value, 'range_low': low, 'range_high': high, 'limit_value': limit,
        'censoring': censoring, 'availability': 'available',
        'publication_detection_status': 'unknown',
        'standardized_error_minus': num['error_minus'], 'standardized_error_plus': num['error_plus'],
        'limit_sigma': limit_sigma(row['limit_type'] + ' ' + row['uncertainty_convention'])
        if censoring != 'none' else '',
        'qualification': row['assumption'],
    }


def ilt_snapshot(spec, measurements, observation):
    source = measurements[spec['measurement_id']]
    return {
        **source_fields(source), 'record_id': spec['record_id'], 'record_origin': 'ledger_text_extraction',
        'observation_id': observation['observation_id'], 'measurement_ids': source['measurement_id'],
        'measurement_link_kind': 'direct_ledger_record', 'source_name': source['source_name'],
        'observable': 'image_peak_brightness', 'statistic': 'maximum_pulse_peak',
        'scope': 'pulse_snapshot', 'unit': 'uJy beam-1',
        'value': convert(spec['value_mjy_per_beam'], Decimal(1000)),
        'censoring': 'none', 'availability': 'available', 'time_resolution_s': '1',
        'publication_detection_status': 'detection', 'evidence_location': spec['location'],
        'reference_keys': spec['reference_key'],
        'qualification': 'Brightest previously detected pulse reimaged at 1-second resolution.',
    }


def ilt_individual_pulses(pulses, measurements):
    for ordinal, pulse in enumerate(pulses, start=1):
        source = measurements[pulse['measurement_id']]
        value = pulse['value']
        yield {
            **source_fields(source), 'record_id': f'R0078:pulse{ordinal}',
            'record_origin': 'ledger_text_extraction', 'observation_id': 'R0078',
            'measurement_ids': source['measurement_id'], 'measurement_link_kind': 'direct_ledger_record',
            'source_name': source['source_name'], 'observable': 'image_peak_brightness',
            'statistic': 'individual_pulse_peak', 'scope': 'pulse_snapshot', 'unit': 'uJy beam-1',
            'value': convert(value, Decimal(1000)),
            'standardized_error_minus': convert(pulse['error'], Decimal(1000)),
            'standardized_error_plus': convert(pulse['error'], Decimal(1000)),
            'censoring': 'none', 'availability': 'available' if value else 'unavailable',
            'missing_reason': '' if value else 'disputed_transcription',
            'time_resolution_s': '8', 'publication_detection_status': 'detection',
            'observation_context': pulse['obs_id'], 'evidence_location': 'Extended Data Table 1',
            'qualification': pulse.get('qualification', ''),
        }

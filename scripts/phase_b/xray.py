"""Normalize existing X-ray luminosities in their published bands and distance contexts."""
import re
from decimal import Decimal

from .common import bound_kind, ledger_values, limit_sigma, report_number, source_fields
from .observation_metadata import temporal_fields

BAND = re.compile(r'(\d+(?:\.\d+)?)–(\d+(?:\.\d+)?) keV')
DISTANCE = re.compile(r'paper d=(\d+(?:\.\d+)?) (k?pc)')
CONFIDENCE = re.compile(r'\b(\d+(?:\.\d+)?)\s*%\s+(?:confidence|errors|credible)', re.I)


def linearize(record, representation):
    if representation != 'log10':
        multiplier = Decimal('1e30') if representation == 'scaled_1e30' else Decimal(1)
        return ledger_values(record, multiplier)
    raw = ledger_values(record)
    transform = lambda v: format(Decimal(10) ** Decimal(v), '.10g') if v else ''
    center = transform(raw['value'])
    result = {
        'value': center, 'lower_bound': transform(raw['lower_bound']),
        'upper_bound': transform(raw['upper_bound']),
        'error_minus': '', 'error_plus': '',
    }
    if center:
        logarithm = Decimal(raw['value'])
        precise_center = Decimal(10) ** logarithm
        if raw['error_minus']:
            result['error_minus'] = format(precise_center - Decimal(10) ** (
                logarithm - Decimal(raw['error_minus'])
            ), '.10g')
        if raw['error_plus']:
            result['error_plus'] = format(Decimal(10) ** (
                logarithm + Decimal(raw['error_plus'])
            ) - precise_center, '.10g')
    return result


def representation(unit):
    return {
        '': 'not_reported',
        'erg s-1': 'linear',
        'erg s^-1': 'linear',
        '10^30 erg s-1': 'scaled_1e30',
        'log10(erg s-1)': 'log10',
    }[unit]


def absorption_convention(row):
    # Only explicit statements about this luminosity qualify. A model name alone is insufficient.
    text = ' '.join(row[k] for k in ('parameter', 'method', 'assumption')).lower()
    if row['measurement_id'] in ('M06052', 'M06053', 'M06054'):
        return 'unknown'
    if 'unabsorbed' in text:
        return 'unabsorbed'
    if 'absorbed/observed' in text:
        return 'absorbed_observed'
    return 'unknown'


def xray_model(row):
    text = ' '.join(row[k] for k in ('parameter', 'component', 'method', 'assumption')).lower()
    if 'blackbody' in row['parameter'].lower():
        return 'blackbody'
    if 'powerlaw' in row['parameter'].lower():
        return 'power_law'
    if 'two-mekal' in text:
        return 'two-temperature MEKAL'
    return ''


def normalize_xray(row, display, context, measurements):
    mid = row['measurement_id']
    original_representation = representation(row['unit'])
    numbers = linearize(row, original_representation)
    rx_band = BAND.fullmatch(display['band_label'])
    band = context.get('energy_range_kev', rx_band.groups() if rx_band else ('', ''))
    energy_type = 'band_limited' if all(band) else (
        'bolometric' if display['band_label'] == 'bolometric' else 'unspecified'
    )
    censoring = bound_kind(row)
    if display['upper_limit']:
        censoring = 'upper_limit'
    if display['lower_limit']:
        censoring = 'lower_limit'
    fixed_distance = DISTANCE.fullmatch(display['distance_label'])
    existing_distance_id = context.get('input_distance_id', '')
    existing_distance = measurements.get(existing_distance_id, {})
    normalization_pc = display['distance_normalization_pc']
    published_distance = ''
    distance_role = 'unspecified'
    if normalization_pc:
        distance_role = 'published_normalization'
    elif existing_distance_id:
        distance_role = (
            'existing_rawdog_adopted_input' if mid == 'M06053' else 'existing_rawdog_model_distance_input'
        )
    elif fixed_distance:
        published_distance = report_number(Decimal(fixed_distance[1]) * (1000 if fixed_distance[2] == 'kpc' else 1))
        distance_role = 'published_assumed_distance' if display['available'] else 'historical_study_context_only'

    value = numbers['value']
    low = context.get('range_low', numbers['lower_bound'])
    high = context.get('range_high', numbers['upper_bound'])
    limit = ''
    limit_range = context.get('normalization_upper_range', ('', ''))
    if censoring == 'upper_limit':
        limit = context.get('upper_limit_value', high or value)
    if censoring == 'lower_limit':
        limit = low or value
    if censoring != 'none':
        value = low = high = ''
    normalization_value = context.get('normalization_value', value) if normalization_pc else ''
    normalization_limit = limit if normalization_pc else ''
    if normalization_pc:
        value = limit = ''
    is_available = display['available']
    record_kind = 'unavailable'
    if not is_available:
        censoring = 'none'
    elif normalization_pc:
        record_kind = 'distance_normalization'
    elif censoring != 'none':
        record_kind = 'censored'
    elif low or high:
        record_kind = 'interval'
    elif value:
        record_kind = 'scalar'

    confidence = CONFIDENCE.search(row['uncertainty_convention'] + ' ' + row['assumption'])
    return {
        **source_fields(row), **temporal_fields(row['epoch_or_state'], row['reference_key'], row['location']),
        'record_kind': record_kind, 'availability': 'available' if is_available else 'unavailable',
        'missing_reason': '' if is_available else 'no_luminosity_recorded_for_this_entry',
        'original_representation': original_representation, 'unit': 'erg s-1' if is_available else '',
        'value': value, 'range_low': low, 'range_high': high, 'limit_value': limit,
        'censoring': censoring,
        'error_minus': numbers['error_minus'], 'error_plus': numbers['error_plus'],
        'uncertainty_representation': (
            'converted_log_offsets' if original_representation == 'log10' and (
                numbers['error_minus'] or numbers['error_plus']
            ) else 'reported_offsets' if numbers['error_minus'] or numbers['error_plus'] else 'none'
        ),
        'uncertainty_basis': context.get('uncertainty_basis', row['uncertainty_convention']),
        'confidence_percent': confidence[1] if confidence else '',
        'limit_sigma': limit_sigma(row['limit_type'] + ' ' + row['uncertainty_convention'])
        if censoring != 'none' else '',
        'approximate': str(bool(context.get('approximate'))).lower(),
        'energy_type': energy_type, 'energy_low_kev': band[0], 'energy_high_kev': band[1],
        'spectral_model': context.get('model', xray_model(row)),
        'absorption_convention': absorption_convention(row),
        'distance_role': distance_role, 'published_distance_pc': published_distance,
        'existing_distance_input_pc': existing_distance.get('value_numeric', ''),
        'existing_distance_input_measurement_id': existing_distance_id,
        'existing_distance_input_reference_keys': existing_distance.get('reference_key', ''),
        'existing_distance_input_error_minus_pc': existing_distance.get('error_minus', ''),
        'existing_distance_input_error_plus_pc': existing_distance.get('error_plus', ''),
        'normalization_distance_pc': normalization_pc,
        'normalization_exponent': '2' if normalization_pc else '',
        'normalization_value': normalization_value, 'normalization_limit_value': normalization_limit,
        'normalization_limit_low': limit_range[0], 'normalization_limit_high': limit_range[1],
        'derivation_route': context.get('derivation_route', (
            'existing_rawdog_distance_based_limit' if existing_distance_id else 'ledger_as_recorded'
        )),
        'input_flux_measurement_id': context.get('input_flux_id', ''),
        'review_note': context.get('review_note', ''),
    }


def development_display(display, normalized):
    """Correct presentation labels while retaining existing web formatter semantics."""
    result = dict(display)
    if normalized['energy_type'] == 'band_limited':
        result['band_label'] = normalized['energy_low_kev'] + '–' + normalized['energy_high_kev'] + ' keV'
    role = normalized['distance_role']
    if role == 'existing_rawdog_adopted_input':
        result['distance_label'] = 'RAWDOG flux-based calculation at adopted d=' + normalized['existing_distance_input_pc'] + ' pc'
    elif role == 'existing_rawdog_model_distance_input':
        result['distance_label'] = 'RAWDOG existing model-distance input d=' + normalized['existing_distance_input_pc'] + ' pc'
    elif role == 'published_normalization':
        result['distance_label'] = 'paper normalization d₀=' + normalized['normalization_distance_pc'] + ' pc'
    return result

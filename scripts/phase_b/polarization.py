"""Typed projections of existing polarization evidence without inferred Stokes values."""
import re
from decimal import Decimal

from .common import bound_kind, flux_unit, ledger_values, limit_sigma, source_fields
from .observation_metadata import ledger_frequency, temporal_fields

STOKES = re.compile(r'(?:^|_)stokes_?(rr|ll|[vqu])(?:_|$)', re.I)
CORRELATION = re.compile(r'(?:^|_)(rr|ll)_stokes(?:_|$)', re.I)
HANDEDNESS = re.compile(r'\b(RCP|LCP)\b', re.I)
OPTICAL_POL_IDS = {
    'M07049', 'M07050', 'M05436', 'M07151', 'M00562', 'M00563', 'M04066', 'M04067', 'M05771',
}


def polarization_records(row):
    parameter = row['parameter'].lower()
    token = STOKES.search(parameter) or CORRELATION.search(parameter)
    stokes = token[1].upper() if token else ''
    unit = row['unit']
    if not stokes and 'polariz' not in parameter:
        return []
    if parameter in ('radio_polarization_frequency', 'radio_polarization_mechanism'):
        return []
    radio = flux_unit(unit)
    fraction = re.fullmatch(r'(?:percent|%|fraction)(?:; (?:RCP|LCP))?', unit)
    component = (
        'circular' if 'circular' in parameter else 'linear' if 'linear' in parameter else 'unspecified'
    )
    handedness = HANDEDNESS.search(unit) or (
        HANDEDNESS.search(row['value_text']) if not (row['value_numeric'] or row['upper_bound']) else None
    )
    definition = row['method'] + ' ' + row['assumption'] + ' ' + row['value_text']
    sign_convention = 'IAU' if 'IAU convention' in definition and (component == 'circular' or stokes == 'V') else ''
    sense = 'unsigned' if component == 'linear' and fraction else 'unspecified'
    if component != 'linear' and (
        'signed' in parameter or 'signed' in definition or (
            fraction and row['value_numeric'] and Decimal(row['value_numeric']) < 0
        )
    ):
        sense = 'signed_as_reported'
    if fraction and ('unsigned' in definition or 'absolute' in definition):
        sense = 'unsigned'
    if fraction:
        observable = 'polarization_fraction'
        normalized_unit = '1'
        factor = Decimal(1) if unit == 'fraction' else Decimal('0.01')
    elif radio and radio[0] in ('flux_density', 'image_peak_brightness'):
        observable = (
            'stokes_brightness' if stokes else 'polarized_brightness'
        ) if radio[0] == 'image_peak_brightness' else (
            'stokes_flux_density' if stokes else 'polarized_flux_density'
        )
        normalized_unit, factor = radio[1:]
    else:
        observable = 'handedness' if handedness else 'polarization_context'
        normalized_unit, factor = '', Decimal(1)

    fields = source_fields(row)
    num = ledger_values(row, factor) if normalized_unit else {}
    censoring = bound_kind(row)
    if censoring == 'none' and ('upper_limit' in parameter or 'upper_bound' in parameter):
        censoring = 'upper_limit'
    limit = ''
    if censoring == 'upper_limit':
        limit = num.get('upper_bound', '') or num.get('value', '')
    if censoring == 'lower_limit':
        limit = num.get('lower_bound', '') or num.get('value', '')
    waveband = (
        'optical'
        if row['measurement_id'] in OPTICAL_POL_IDS
        or 'optical' in parameter
        or 'optical' in unit.lower()
        else 'radio'
    )
    base = {
        **fields, **ledger_frequency(row), **temporal_fields(
            row['epoch_or_state'], row['reference_key'], row['location']
        ),
        'record_id': row['measurement_id'], 'observable': observable, 'waveband': waveband,
        'polarization_component': component,
        'stokes_or_correlation': stokes, 'handedness': handedness[0].upper() if handedness else '',
        'sign_representation': sense if fraction else 'unspecified',
        'sign_convention': sign_convention if (fraction or stokes == 'V') else '',
        'unit': normalized_unit, 'value': num.get('value', '') if censoring == 'none' else '',
        'range_low': num.get('lower_bound', '') if censoring == 'none' else '',
        'range_high': num.get('upper_bound', '') if censoring == 'none' else '',
        'limit_value': limit, 'censoring': censoring,
        'error_minus': num.get('error_minus', ''), 'error_plus': num.get('error_plus', ''),
        'availability': 'numerical' if any(num.values()) else 'text_only',
        'limit_sigma': limit_sigma(row['limit_type'] + ' ' + row['uncertainty_convention'])
        if censoring != 'none' else '',
    }
    if row['measurement_id'] == 'M07050':
        # Qualitative "a few percent at most" must remain context rather than a hard <3% bound.
        base.update(
            observable='polarization_context', waveband='optical',
            censoring='none', unit='', value='', range_low='', range_high='',
            limit_value='', limit_sigma='', availability='text_only',
        )
        return [base]
    if row['measurement_id'] == 'M04363':
        # Methods give three pulse-specific limits in a single ledger value.
        return [
            {**base, 'record_id': f'M04363:{epoch}', 'censoring': 'upper_limit',
             'limit_value': str(Decimal(value) / 100), 'sign_representation': 'unsigned',
             'availability': 'numerical', 'pulse_context': epoch}
            for value, epoch in re.findall(r'<(\d+\.\d+)% \((L\d+)\)', row['value_text'])
        ]
    return [base]

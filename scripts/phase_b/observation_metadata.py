"""Frequency and time metadata with conservative provenance handling."""
import re
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from .common import report_number

FREQ_RANGE = re.compile(r'(\d+(?:\.\d+)?)\s*[-–−]\s*(\d+(?:\.\d+)?)(?:\s*GHz)?')
MJD = re.compile(r'\bMJD\s+(?:start\s+)?(\d{5}(?:\.\d+)?)\b', re.I)
ISO_TIME = re.compile(
    r'\b(\d{4}-\d\d-\d\d)(?:[ T](\d\d:\d\d(?::\d\d(?:\.\d+)?)?)(?:\s*(UTC|UT|TDB|TT)\b)?|\s*(UTC|UT)\b)?'
)
MJD_EPOCH = datetime(1858, 11, 17, tzinfo=timezone.utc)


def frequency_fields(text, evidence_key='', location='', *, setup=None, legacy=False):
    """Return explicit frequency roles. A range never makes a reference frequency."""
    setup = setup or {}
    center = setup.get('center_ghz', '')
    bandwidth = setup.get('bandwidth_ghz', '')
    low = setup.get('low_ghz', '')
    high = setup.get('high_ghz', '')
    bounds_type = setup.get('bounds_type', '')
    bound_source = evidence_key if low else ''
    if center and bandwidth and not low:
        low = report_number(Decimal(center) - Decimal(bandwidth) / 2)
        high = report_number(Decimal(center) + Decimal(bandwidth) / 2)
        bounds_type = 'derived_nominal_center_plus_minus_half_bandwidth'
        bound_source = evidence_key
    if not low and not center and (interval := FREQ_RANGE.fullmatch(text)):
        low, high = interval.groups()
        bounds_type = 'legacy_band_unverified' if legacy else 'reported_range_unspecified_coverage'
        bound_source = 'v1.0.4 observation summary' if legacy else evidence_key
    reference = setup.get('reference_ghz', center)
    reference_type = setup.get('reference_type', 'nominal_center' if center else '')
    return {
        'frequency_reference_ghz': reference,
        'frequency_reference_type': reference_type,
        'frequency_nominal_center_ghz': center,
        'frequency_nominal_bandwidth_ghz': bandwidth,
        'frequency_low_ghz': low, 'frequency_high_ghz': high,
        'frequency_bounds_type': bounds_type,
        'frequency_reference_source': setup.get('reference_key', evidence_key) if reference else '',
        'frequency_bounds_source': bound_source,
        'frequency_evidence_location': setup.get('location', location) if (setup or not legacy) else '',
        'frequency_original_text': text,
    }


def text_is_barrett_band(text):
    return text in {'4.464-6.512', '7.964-10.012', '20.060-22.108', '7.928-12.024'}


def observation_frequency(legacy, context, pulse=None):
    setup = context.get('frequency', {})
    if pulse:
        setup = {
            'reference_ghz': report_number(Decimal(pulse['frequency_mhz']) / 1000),
            'reference_type': 'reported_pulse_table_center',
        }
    elif legacy['radio_reference_keys'] == 'Barrett+20' and text_is_barrett_band(
        legacy['radio_band_ghz_as_reported']
    ):
        low, high = FREQ_RANGE.fullmatch(legacy['radio_band_ghz_as_reported']).groups()
        setup = {'low_ghz': low, 'high_ghz': high, 'bounds_type': 'reported_observing_band',
                 'reference_key': 'Barrett+20', 'location': '§3.1, receiver setup by semester'}
    elif legacy['observation_id'] == 'R0076':
        setup = {'reference_ghz': '5.5', 'reference_type': 'reported_compilation_reference',
                 'reference_key': 'Ridder+23', 'location': 'Table 3'}
    key = setup.get('reference_key', context.get('reference_key', legacy['radio_reference_keys']))
    fields = frequency_fields(
        legacy['radio_band_ghz_as_reported'], key, context.get('location', ''), setup=setup, legacy=True
    )
    if key == 'Hewitt+20':
        fields.update(
            frequency_compilation_low_ghz='0.43', frequency_compilation_high_ghz='2.1',
            frequency_compilation_reference_key='Ridder+23',
            frequency_compilation_status='reported_for_this_row_in_table_4',
        )
        if legacy['source_name'] in ('RW Sex', 'V603 Aql'):
            fields.update(frequency_compilation_low_ghz='0.86', frequency_compilation_high_ghz='1.7',
                          frequency_compilation_status='reported_for_this_row_in_table_4')
    return fields


def ledger_frequency(row):
    candidates = re.findall(r'(?<![\d.])(\d+(?:\.\d+)?\s*[-–−]\s*\d+(?:\.\d+)?)\s*GHz\b',
                            row['epoch_or_state'] + ' ' + row['method'])
    bounds = {FREQ_RANGE.fullmatch(value).groups() for value in candidates}
    text = '-'.join(next(iter(bounds))) if len(bounds) == 1 else ''
    return frequency_fields(text, row['reference_key'], row['location'])


def mjd_utc_iso(mjd):
    microseconds = Decimal(mjd) * 86400000000
    instant = MJD_EPOCH + timedelta(microseconds=int(microseconds.to_integral_value()))
    text = instant.isoformat(timespec='microseconds').removesuffix('+00:00').rstrip('0').rstrip('.')
    return text + 'Z'


def temporal_fields(text, reference='', location='', *, start_mjd_utc='', emission_state=''):
    """Record reported precision and explicit time scales without inferring a scale."""
    times = {match.groups() for match in ISO_TIME.finditer(text)}
    mjds = set(MJD.findall(text))
    mjd = start_mjd_utc or (next(iter(mjds)) if len(mjds) == 1 else '')
    stamp = ''
    scale = ''
    precision = ''
    role = ''
    if start_mjd_utc:
        stamp = mjd_utc_iso(mjd)
        scale = 'UTC'
        precision = 'MJD input precision'
        role = 'observation_start'
    elif len(times) == 1:
        date, clock, scale, date_scale = next(iter(times))
        scale = scale or date_scale or ''
        stamp = date + ('T' + clock if clock else '')
        precision = 'calendar_date' if not clock else (
            'fractional_second' if '.' in clock else 'second' if len(clock.split(':')) == 3 else 'minute'
        )
        role = 'reported_epoch'
    return {
        'time_original_text': text, 'time_mjd': mjd,
        'time_mjd_precision_days': str(Decimal(1).scaleb(-len(mjd.partition('.')[2]))) if mjd else '',
        'time_iso': stamp, 'time_scale': scale, 'time_precision': precision, 'time_role': role,
        'time_reference_keys': reference if stamp or mjd else '',
        'time_evidence_location': location if stamp or mjd else '',
        'emission_state': emission_state,
    }

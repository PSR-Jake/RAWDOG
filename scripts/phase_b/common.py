"""Shared readers and numerical conventions for the additive Phase B views."""
import csv
import io
import json
import re
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / 'data/v1.0.4'
PHASE = ROOT / 'data/phase-b-v1'
SCHEMA_VERSION = '1.0.0'

MEASURE_FIELDS = ('value', 'error_minus', 'error_plus', 'lower_bound', 'upper_bound')
LEDGER_NUMERIC = ('value_numeric', 'error_minus', 'error_plus', 'lower_bound', 'upper_bound')


def read_csv(path):
    with path.open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def csv_bytes(rows):
    fields = dict.fromkeys(key for row in rows for key in row)
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8')


def ids(text):
    return [key.strip() for key in text.split(';') if key.strip()]


def index(rows, key):
    result = {row[key]: row for row in rows}
    if len(result) != len(rows) or '' in result:
        raise ValueError(f'Missing or duplicate {key}')
    return result


def report_number(value):
    if value == '' or value is None:
        return ''
    return str(Decimal(value).normalize())


def convert(value, factor):
    return report_number(Decimal(value) * factor) if value != '' else ''


def flux_unit(unit):
    match = re.fullmatch(r'(uJy|μJy|µJy|microJy|mJy|Jy)(?: (beam\^?-1|s|ms))?', unit)
    if not match:
        return None
    unit, qualifier = match.groups()
    factor = {'mJy': Decimal(1000), 'Jy': Decimal(1000000)}.get(unit, Decimal(1))
    if qualifier in ('s', 'ms'):
        return 'fluence', 'uJy s', factor / (1000 if qualifier == 'ms' else 1)
    if qualifier:
        return 'image_peak_brightness', 'uJy beam-1', factor
    return 'flux_density', 'uJy', factor


def ledger_values(row, factor=Decimal(1)):
    return {key: convert(row[original], factor) for key, original in zip(MEASURE_FIELDS, LEDGER_NUMERIC)}


def source_fields(row):
    return {
        'source_id': row['source_id'], 'measurement_id': row['measurement_id'],
        'parameter': row['parameter'], 'component': row['component'],
        'original_value': row['value_numeric'], 'original_unit': row['unit'],
        'original_error_minus': row['error_minus'], 'original_error_plus': row['error_plus'],
        'original_lower_bound': row['lower_bound'], 'original_upper_bound': row['upper_bound'],
        'original_limit_type': row['limit_type'], 'original_text': row['value_text'],
        'uncertainty_convention': row['uncertainty_convention'],
        'reference_keys': row['reference_key'], 'evidence_location': row['location'],
        'original_method': row['method'], 'original_assumption': row['assumption'],
        'original_epoch_or_state': row['epoch_or_state'],
        'original_is_derived': row['is_derived'], 'original_derived_from': row['derived_from'],
    }


def limit_sigma(text):
    match = re.search(r'\b([1-9]\d*(?:\.\d+)?)\s*[- ]?\s*(?:σ|sigma)\b', text, re.I)
    return match[1] if match else ''


def bound_kind(row):
    label = row['limit_type'].lower()
    if 'upper' in label and 'lower' not in label:
        return 'upper_limit'
    if 'lower' in label and 'upper' not in label:
        return 'lower_limit'
    return 'none'

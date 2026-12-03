"""Generate isotropic-equivalent radio luminosities and record eligibility."""
from datetime import date, timedelta
from math import hypot, pi
import re

from phase_b.common import ids
from phase_b.radio import ledger_radio
from phase_b.observation_metadata import ledger_frequency, temporal_fields

from .distances import ALTERNATIVES, field
from .relationships import default_selection, relations

PC_CM = 3.08567758149e18
RADIO_FACTOR = 4 * pi * PC_CM**2 * 1e-29
FLUX_FIELDS = ('value', 'range_low', 'range_high', 'limit_value')
SHAPES = ('value', 'range_low', 'range_high', 'limit')
NON_I = re.compile(
    r'polariz|(?:^|_)(?:rr|ll)(?:_|$)|(?:^|_)stokes_?(?:rr|ll|[vqu])(?:_|$)|image_(?:max|rms)', re.I
)
NOMINAL_BARRETT = {'4.464-6.512': 5.488, '7.964-10.012': 8.988,
                   '20.060-22.108': 21.084, '7.928-12.024': 9.976}


def supplemental(measurement):
    row = ledger_radio(measurement)
    row.update(ledger_frequency(measurement))
    row.update(temporal_fields(measurement['epoch_or_state'], measurement['reference_key'],
                               measurement['location']))
    return row


def radio_context(row, ledger):
    """Use exact reference frequencies or explicitly identified nominal setups."""
    rid = row['record_id']
    linked = [ledger[mid] for mid in ids(row['measurement_ids'])]
    primary = linked[0]
    band = row.get('frequency_original_text') or ''
    ref = row.get('frequency_reference_ghz')
    reference_type = row.get('frequency_reference_type', '')
    provenance = row.get('frequency_reference_source', '')
    location = row.get('frequency_evidence_location', '')
    refs = row['reference_keys']
    method = primary['method']
    epoch = primary['epoch_or_state']
    parameter = primary['parameter']
    if not ref:
        if refs == 'Barrett+20' and band in NOMINAL_BARRETT:
            ref, reference_type, provenance, location = (
                NOMINAL_BARRETT[band], 'nominal_receiver_center_from_reported_symmetric_edges',
                'Barrett+20', '§3.1 semester receiver setup')
        elif rid.startswith('R0078'):
            ref, reference_type, provenance, location = (
                0.144, 'reported_band_reference', 'deRuiter+25', 'LOFAR Methods, 120–168 MHz reference')
        elif rid == 'R0097' or (row['scope'] == 'individual_burst' and
                               'ASKAP' in epoch and '0.799-1.090' in band):
            ref, reference_type, provenance, location = (
                0.943, 'nominal_receiver_center', 'Anumarlapudi+25', 'Appendix A1.1 ASKAP EMU setup')
        elif rid in {'R0032', 'R0033', 'R0064', 'M06286'}:
            ref, reference_type, provenance, location = (
                3, 'nominal_survey_reference', 'Ridder+23', '§2 VLASS nominal 3 GHz continuum setup')
        elif rid in {'R0088', 'R0091', 'R0094'}:
            ref, reference_type, provenance, location = (
                3, 'nominal_covered_band_center', 'Ridder+25_QSVir', '§2 and Table 2, VLA S band')
        else:
            frequency_text = re.sub(r'\d+(?:\.\d+)?\s*[-–−]\s*\d+(?:\.\d+)?\s*GHz', '', method + ' ' + epoch)
            matches = set(re.findall(r'(?<![\d.])(\d+(?:\.\d+)?)[\s-]*GHz\b', frequency_text))
            if len(matches) == 1 and 'feature centered' not in epoch and 'bandwidth' not in frequency_text.lower():
                ref, reference_type, provenance, location = (
                    matches.pop(), 'stated_observing_frequency', primary['reference_key'], primary['location'])
    scope, statistic = row['scope'], row['statistic']
    if rid in ('R0077', 'R0078', 'R0079') or statistic == 'individual_pulse_peak':
        category = 'pulse'
    elif statistic.startswith('maximum_'):
        category = 'maximum_pulse'
    elif scope == 'individual_burst' or 'burst_peak' in parameter:
        category = 'burst'
    elif scope == 'continuum_image' or (
        'VLASS' in epoch or 'continuum' in method.lower() or refs == 'Barrett+20' or
        rid in ('R0088', 'R0091', 'R0094')
    ):
        category = 'continuum'
    else:
        category = 'unspecified'
    if rid.startswith('R0078:pulse'):
        epoch_date = re.search(r'\b\d{4}-\d{2}-\d{2}\b', primary['value_text'])
        if epoch_date:
            epoch = primary['value_text'].split(';', 1)[0]
    timestamp = row.get('time_iso', '')
    mjd = row.get('time_mjd', '')
    time_qualification = ''
    if timestamp and mjd and len(timestamp) >= 10:
        try:
            mjd_day = date(1858, 11, 17) + timedelta(days=int(float(mjd)))
            if abs((date.fromisoformat(timestamp[:10]) - mjd_day).days) > 1:
                timestamp = ''
                time_qualification = 'reported_calendar_date_conflicts_with_mjd'
        except ValueError:
            time_qualification = 'calendar_or_mjd_unparseable'
    return {
        'frequency_ghz': field(ref), 'frequency_reference_type': reference_type,
        'frequency_reference_source': provenance, 'frequency_evidence_location': location,
        'frequency_low_ghz': field(row.get('frequency_low_ghz')),
        'frequency_high_ghz': field(row.get('frequency_high_ghz')),
        'frequency_bounds_type': row.get('frequency_bounds_type', ''),
        'emission_category': category, 'epoch_text': row.get('time_original_text') or epoch,
        'time_iso': timestamp, 'time_mjd': mjd, 'time_qualification': time_qualification,
        'time_scale': row.get('time_scale', ''), 'time_resolution_s': field(row.get('time_resolution_s')),
        'integration_s': 900 if rid == 'R0081' else field(row.get('time_resolution_s')),
        'event_count': int(row['event_count']) if row.get('event_count') else None,
    }


def flux_decision(row, primary, rules):
    rid = row['record_id']
    fields = [field(row[k]) for k in FLUX_FIELDS]
    if rid == 'R0078:pulse7':
        return 'withheld', 'disputed_ilt_pulse_amplitude'
    if NON_I.search(primary.get('parameter', '')) or 'polarized flux density, not percent' in row.get('qualification', ''):
        return 'ineligible', 'not_total_intensity'
    if primary.get('measurement_id') == 'M00557':
        return 'ineligible', 'image_noise_statistic_not_source_flux'
    if row['observable'] == 'image_peak_brightness' and rid not in rules and any(x is not None for x in fields):
        return 'withheld', 'point_source_conversion_unverified'
    if row['observable'] == 'fluence':
        return 'ineligible', 'fluence_or_unknown_observable'
    if not any(x is not None for x in fields):
        return 'unavailable', 'no_usable_numeric_value'
    if row['observable'] not in ('flux_density', 'image_peak_brightness'):
        return 'ineligible', 'fluence_or_unknown_observable'
    if any(x is not None and x <= 0 for x in fields):
        return 'ineligible', 'nonpositive_flux_or_bound'
    if row['unit'] not in ('uJy', 'uJy beam-1'):
        return 'withheld', 'unrecognized_flux_unit'
    return 'eligible', ''


def uncertainty(output, source, dist, base):
    value = source[0]
    distance = dist['distance_pc']
    low, high = (dist.get(k) for k in ('distance_lower_pc', 'distance_upper_pc'))
    for val, shape in zip(source, SHAPES):
        if val is None:
            continue
        for endpoint, label in ((low, 'lower'), (high, 'upper')):
            if endpoint is not None:
                result = val * RADIO_FACTOR * endpoint**2
                output[f'lnu_{shape}_distance_only_{label}_erg_s_hz'] = result
                if output['frequency_ghz']:
                    output[f'nu_lnu_{shape}_distance_only_{label}_erg_s'] = result * output['frequency_ghz'] * 1e9

    minus, plus = output['flux_error_minus_ujy'], output['flux_error_plus_ujy']
    if value is not None:
        for error, side in ((minus, 'minus'), (plus, 'plus')):
            if error is not None:
                output[f'lnu_flux_only_error_{side}_erg_s_hz'] = error * base
                if output['frequency_ghz']:
                    output[f'nu_lnu_flux_only_error_{side}_erg_s'] = error * base * output['frequency_ghz'] * 1e9
    # An explicitly statistical 1-sigma distance may be combined with independent 1-sigma radio noise.
    # The approved distance inputs are mainly posterior intervals or model-fit offsets.
    combined = None
    if (value is not None and minus is not None and minus > 0 and minus == plus and
        low is not None and high is not None and abs((distance - low) - (high - distance)) < 1e-9 and
        0 < (high - distance) / distance < 0.1 and minus / value < 0.1 and
        dist['distance_uncertainty_representation'] == 'independent_statistical_1sigma' and
        output['flux_uncertainty_basis'] == 'independent_statistical_1sigma'):
        combined = hypot(minus * base, 2 * (high - distance) / distance * value * base)
    output['lnu_combined_statistical_error_erg_s_hz'] = combined
    output['nu_lnu_combined_statistical_error_erg_s'] = (
        combined * output['frequency_ghz'] * 1e9 if combined is not None and output['frequency_ghz'] else None)
    output['uncertainty_status'] = (
        'combined_independent_statistical' if combined is not None else
        'conditional_censored_distance_sensitivity' if output['censoring'] != 'none' and (low or high) else
        'conditional_censored_missing_distance_interval' if output['censoring'] != 'none' else
        'separate_flux_and_distance_only' if minus is not None and plus is not None and low and high else
        'incomplete_uncertainty'
    )


def luminosity(output, dist, distance_role):
    result = dict(output)
    result.update(distance_role=distance_role, distance_pc=dist.get('distance_pc'),
                  distance_lower_pc=dist.get('distance_lower_pc'),
                  distance_upper_pc=dist.get('distance_upper_pc'),
                  distance_measurement_id=dist.get('distance_measurement_id', ''),
                  distance_uncertainty_representation=dist.get('distance_uncertainty_representation', ''),
                  distance_uncertainty_convention=dist.get('distance_uncertainty_convention', ''),
                  normalization_distance_pc=None, uncertainty_status='not_evaluated')
    if result['eligibility_status'] != 'eligible':
        result['distance_role'] = 'not_applicable'
        return result
    values = [result[f'flux_{shape}_ujy'] for shape in SHAPES]
    distance = result['distance_pc']
    absolute = distance is not None
    if not absolute:
        result.update(distance_role='reference_normalization_only', normalization_distance_pc=1000,
                      uncertainty_status='normalization_only_flux_offsets_available'
                      if result['flux_error_minus_ujy'] is not None and result['flux_error_plus_ujy'] is not None
                      else 'normalization_only_incomplete_uncertainty')
        if result['censoring'] != 'none':
            result['uncertainty_status'] = 'reference_normalized_censored'
    factor = RADIO_FACTOR * (distance if absolute else 1000)**2
    freq_factor = (result['frequency_ghz'] or 0) * 1e9
    suffix = '' if absolute else '_at_1kpc'
    for value, shape in zip(values, SHAPES):
        if value is not None:
            result[f'lnu_{shape}{suffix}_erg_s_hz'] = value * factor
            if freq_factor:
                result[f'nu_lnu_{shape}{suffix}_erg_s'] = value * factor * freq_factor
    if absolute:
        uncertainty(result, values, dist, factor)
    elif values[0] is not None:
        for side in ('minus', 'plus'):
            error = result[f'flux_error_{side}_ujy']
            if error is not None:
                result[f'lnu_flux_only_error_{side}_at_1kpc_erg_s_hz'] = error * factor
                if freq_factor:
                    result[f'nu_lnu_flux_only_error_{side}_at_1kpc_erg_s'] = error * factor * freq_factor
    return result


def products(phase_b_radio, ledger, distances, distance_evidence, image_config):
    radio = phase_b_radio + [supplemental(ledger['M04481'])]
    relation = relations(radio, ledger)
    rules = {rid: rule for rule in image_config.values() for rid in rule['records']}
    if set(rules) - relation.keys():
        raise ValueError('An image policy references a missing radio record')
    default, alternatives, images = [], [], []
    for row in radio:
        rid, sid = row['record_id'], row['source_id']
        related = relation[rid]
        original = ledger.get(related['primary_measurement_id'], {})
        status, reason = flux_decision(row, original, rules)
        context = radio_context(row, ledger)
        numeric = {f'flux_{shape}_ujy': field(row[key]) if status == 'eligible' else None
                   for key, shape in zip(FLUX_FIELDS, SHAPES)}
        if (status == 'eligible' and row.get('uncertainty_representation', '') == 'reported_range'
            and numeric['flux_value_ujy'] is not None and row.get('adopted_error_minus')
            and row.get('adopted_error_plus') and numeric['flux_range_low_ujy'] is None
            and numeric['flux_range_high_ujy'] is None):
            value = numeric['flux_value_ujy']
            numeric['flux_range_low_ujy'] = value - float(row['adopted_error_minus'])
            numeric['flux_range_high_ujy'] = value + float(row['adopted_error_plus'])
        is_image = row['observable'] == 'image_peak_brightness'
        rule = rules.get(rid, {})
        if is_image:
            images.append({
                'radio_record_id': rid, 'source_id': sid, 'observation_id': row.get('observation_id'),
                'input_measurement_ids': row['measurement_ids'], 'conversion_status': status,
                'original_image_unit': row['original_unit'], 'image_unit': row['unit'],
                'image_value_ujy_beam': field(row['value']), 'image_limit_ujy_beam': field(row['limit_value']),
                'image_range_low_ujy_beam': field(row['range_low']), 'image_range_high_ujy_beam': field(row['range_high']),
                **numeric, 'limit_sigma': row['limit_sigma'], 'image_rms_ujy_beam': row.get('image_rms_ujy_per_beam') or (10 if rid == 'M04481' else None),
                'image_rms_origin': 'limit divided by reported 3σ' if rid == 'M04481' else
                'reported local image RMS' if row.get('image_rms_ujy_per_beam') else '',
                'source_statistic': row['statistic'], 'source_scope': row['scope'],
                'censoring': row['censoring'], 'integration_s': context['integration_s'],
                'time_resolution_s': context['time_resolution_s'],
                'reported_error_minus': row.get('original_error_minus'), 'reported_error_plus': row.get('original_error_plus'),
                'reference_keys': rule.get('reference_keys', row['reference_keys']),
                'evidence_location': rule.get('location', row['evidence_location']),
                'assumption': rule.get('basis', row['qualification']), 'resolution_note': rule.get('resolution', ''),
                'conversion_method': 'unresolved_point_source_peak_numeric_equivalence' if rule else '',
                'withheld_reason': reason,
            })
        base = {
            **related, 'radio_record_id': rid, 'observation_id': row.get('observation_id'), 'source_name': row['source_name'],
            'eligibility_status': status, 'eligibility_reason': reason,
            'observable': row['observable'],
            'statistic': 'unspecified' if rid == 'R0079' else row['statistic'],
            'scope': 'pulse_ensemble' if rid == 'R0079' else row['scope'],
            'rawdog_evidence_class': row.get('rawdog_evidence_class', ''),
            'publication_detection_status': 'non_detection' if rid in ('M06021', 'M06286', 'M04481')
            else 'detection' if rid == 'R0079'
            else row['publication_detection_status'],
            'reference_keys': row['reference_keys'], 'evidence_location': row['evidence_location'],
            'censoring': row['censoring'], 'limit_sigma': row['limit_sigma'],
            'conditional_limit': status == 'eligible' and row['censoring'] != 'none',
            'emission_state': row.get('emission_state', ''), **context, **numeric,
            'flux_error_minus_ujy': field(row.get('standardized_error_minus') or row.get('adopted_error_minus'))
            if status == 'eligible' and row['censoring'] == 'none' and row.get('uncertainty_representation', '') != 'reported_range' else None,
            'flux_error_plus_ujy': field(row.get('standardized_error_plus') or row.get('adopted_error_plus'))
            if status == 'eligible' and row['censoring'] == 'none' and row.get('uncertainty_representation', '') != 'reported_range' else None,
            'reported_offset_minus_ujy': field(row.get('adopted_error_minus')),
            'reported_offset_plus_ujy': field(row.get('adopted_error_plus')),
            'range_low_error_ujy': field(row.get('range_low_error')), 'range_high_error_ujy': field(row.get('range_high_error')),
            'flux_uncertainty_basis': row.get('uncertainty_basis', ''),
            'flux_uncertainty_convention': row['uncertainty_convention'],
            'flux_uncertainty_representation': row.get('uncertainty_representation', ''),
            'quality_flags': '; '.join(flag for flag, present in (
                ('point_source_approximation', is_image and status == 'eligible'),
                ('approximate_as_reported', row.get('approximate') == 'true'),
                ('distance_model_dependent', distances[sid].get('distance_kind') == 'model_dependent'),
                ('calendar_mjd_disagreement', bool(context['time_qualification'])),
                ('marginal_signal', row.get('rawdog_evidence_class') == 'Marginal reported signal'),
            ) if present),
            'flux_origin': 'image_peak_point_source_interpretation' if is_image and status == 'eligible'
            else 'standardized_flux_density' if status == 'eligible' else '',
            'frequency_scaled_status': 'available' if status == 'eligible' and context['frequency_ghz'] else
            'reference_frequency_unavailable' if status == 'eligible' else 'ineligible',
            'method': 'isotropic_equivalent_4pi_d_squared_snu' if status == 'eligible' else '',
            'recommended_group_representative': False,
        }
        default.append({'product_id': 'RAD:' + rid, **luminosity(base, distances[sid], 'preferred')})
        alternative = ALTERNATIVES.get(row['source_name'])
        if alternative and status == 'eligible':
            alternatives.append({'product_id': f'RAD:{rid}@{alternative}',
                                 'default_product_id': 'RAD:' + rid,
                                 **luminosity(base, distance_evidence[alternative], 'alternative')})
    default_selection(default)
    group_sizes = {row['observation_group_id']: row['rows_per_observation_group'] for row in default}
    for row in alternatives:
        row['rows_per_observation_group'] = group_sizes[row['observation_group_id']]
    return default, alternatives, images, list(relation.values())

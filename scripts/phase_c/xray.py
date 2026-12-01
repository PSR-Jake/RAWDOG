"""Rescale approved X-ray luminosity representations without changing models or bands."""
from math import pi

from .distances import field
from .radio import PC_CM


def products(rows, distances, ledger, policy):
    outputs = []
    compatible = set(policy['distance_square_compatible'])
    for row in rows:
        mid, sid = row['measurement_id'], row['source_id']
        adopted = distances[sid]
        distance = adopted['distance_pc']
        normalization = field(row['normalization_distance_pc'])
        published_distance = field(row['published_distance_pc'])
        original_distance = field(row['existing_distance_input_pc']) or normalization or published_distance
        existing_id = row['existing_distance_input_measurement_id']
        input_flux_id = policy['existing_flux_inputs'].get(mid, row['input_flux_measurement_id'])
        numeric = {key: field(row[key]) for key in (
            'value', 'range_low', 'range_high', 'limit_value', 'normalization_value',
            'normalization_limit_value', 'normalization_limit_low', 'normalization_limit_high')}
        parent = policy['shared_with'].get(mid, mid)
        if ledger[parent]['source_id'] != sid:
            raise ValueError(f'Invalid X-ray relationship {mid} to {parent}')
        status, method, reason, factor = 'withheld', '', '', None
        if row['record_kind'] == 'unavailable':
            status, reason = 'unavailable', 'no_reported_luminosity'
        elif distance is None:
            reason = 'no_preferred_distance'
        elif existing_id:
            if existing_id == adopted['distance_measurement_id'] and original_distance == distance:
                status, method = 'existing_retained', 'existing_rawdog_derivation_at_adopted_distance'
                factor = 1.0
            else:
                reason = 'existing_derivation_uses_different_distance'
        elif mid in policy['withheld']:
            reason = policy['withheld'][mid]
        elif not original_distance or original_distance <= 0:
            reason = 'original_distance_not_established'
        elif mid not in compatible:
            reason = 'distance_square_compatibility_unverified'
        elif normalization and row['normalization_exponent'] != '2':
            reason = 'distance_exponent_not_verified'
        else:
            status = 'rescaled'
            method = 'evaluate_published_d_squared_normalization' if normalization else 'rescale_published_luminosity_d_squared'
            factor = (distance / original_distance) ** 2
        # Limit alternatives are model-conditioned thresholds, not an interval in a detection.
        shapes = {
            'value': numeric['normalization_value'] if normalization else numeric['value'],
            'range_low': numeric['range_low'], 'range_high': numeric['range_high'],
            'limit': numeric['normalization_limit_value'] if normalization else numeric['limit_value'],
            'model_limit_low': numeric['normalization_limit_low'],
            'model_limit_high': numeric['normalization_limit_high'],
        }
        output = {**row, 'product_id': 'XRAY:' + mid, 'observation_group_id': 'XOBS:' + parent,
                  'shared_input_parent_measurement_id': parent, 'rescaling_status': status,
                  'rescaling_method': method, 'withheld_reason': reason, 'rescaling_factor': factor,
                  'preferred_distance_pc': distance, 'preferred_distance_measurement_id': adopted['distance_measurement_id'],
                  'distance_lower_pc': adopted.get('distance_lower_pc'),
                  'distance_upper_pc': adopted.get('distance_upper_pc'),
                  'distance_uncertainty_representation': adopted.get('distance_uncertainty_representation', ''),
                  'distance_uncertainty_convention': adopted.get('distance_uncertainty_convention', ''),
                  'original_evaluation_distance_pc': original_distance, 'related_flux_measurement_id': input_flux_id,
                  'conditional_at_adopted_distance': factor is not None and row['censoring'] != 'none'}
        for key, value in shapes.items():
            output[f'at_adopted_{key}_erg_s'] = value * factor if factor is not None and value is not None else None
            # Retained catalog derivations may already encode the distance error. Keep those
            # published/generated errors once and do not calculate a second contribution.
            for side in ('lower', 'upper'):
                endpoint = adopted.get(f'distance_{side}_pc')
                output[f'{key}_distance_only_{side}_erg_s'] = (
                    value * (endpoint / original_distance)**2
                    if status == 'rescaled' and endpoint is not None and value is not None else None)
        err_minus, err_plus = field(row['error_minus']), field(row['error_plus'])
        uncertainty = 'not_evaluated'
        if status == 'existing_retained':
            uncertainty = 'existing_errors_preserved' if err_minus is not None or err_plus is not None else 'incomplete_uncertainty'
        elif status == 'rescaled':
            uncertainty = (
                'conditional_censored_distance_only' if row['censoring'] != 'none' else
                'published_error_decomposition_unavailable' if err_minus is not None or err_plus is not None else
                'incomplete_uncertainty'
            )
        output['uncertainty_status'] = uncertainty
        if input_flux_id and ledger[input_flux_id]['source_id'] != sid:
            raise ValueError(f'Cross-source X-ray flux input for {mid}')
        outputs.append(output)
    return outputs


# Source-reviewed flux routes. Keep models distinct even when they share an exposure.
DIRECT_FLUX = {
    'M04778': ('M04779', 'unabsorbed source spectrum', 0.5, 10),
    'M04371': ('M04373', 'unabsorbed blackbody kT=0.3 keV', 0.3, 10),
    'M04372': ('M04373', 'unabsorbed power law Gamma=2', 0.3, 10),
}


def direct_flux_routes(rows, ledger, distances):
    by_id = {row['measurement_id']: row for row in rows}
    for flux_id, (luminosity_id, model, low, high) in DIRECT_FLUX.items():
        flux, lum = ledger[flux_id], by_id[luminosity_id]
        sid = flux['source_id']
        adopted = distances[sid]
        distance = adopted['distance_pc']
        if lum['source_id'] != sid or flux['unit'] != 'erg cm-2 s-1':
            raise ValueError(f'Invalid direct X-ray flux route from {flux_id}')
        if not distance:
            continue
        is_limit = bool(flux['upper_bound'] and 'upper' in flux['limit_type'])
        value = field(flux['upper_bound'] if is_limit else flux['value_numeric'])
        factor = 4 * pi * (distance * PC_CM) ** 2
        result = {
            'product_id': 'XFLUX:' + flux_id, 'source_id': sid,
            'flux_measurement_id': flux_id, 'related_luminosity_measurement_id': luminosity_id,
            'observation_group_id': lum['observation_group_id'], 'reference_keys': flux['reference_key'],
            'evidence_location': flux['location'], 'epoch_or_state': flux['epoch_or_state'],
            'energy_low_kev': low, 'energy_high_kev': high, 'spectral_model': model,
            'flux_value_erg_cm2_s': None if is_limit else value,
            'flux_limit_erg_cm2_s': value if is_limit else None,
            'censoring': 'upper_limit' if is_limit else 'none',
            'distance_pc': distance, 'distance_measurement_id': adopted['distance_measurement_id'],
            'distance_uncertainty_convention': adopted['distance_uncertainty_convention'],
            'method': 'direct_isotropic_equivalent_4pi_d_squared_fx',
            'value_erg_s': None if is_limit else factor * value,
            'limit_erg_s': factor * value if is_limit else None,
            'flux_uncertainty_convention': flux['uncertainty_convention'],
            'uncertainty_status': 'conditional_censored_distance_only' if is_limit else 'separate_flux_and_distance_only',
        }
        for side, error_side in (('lower', 'minus'), ('upper', 'plus')):
            endpoint = adopted.get(f'distance_{side}_pc')
            error = field(flux[f'error_{error_side}'])
            result[f'distance_only_{side}_erg_s'] = 4 * pi * (endpoint * PC_CM)**2 * value if endpoint else None
            result[f'flux_only_error_{error_side}_erg_s'] = factor * error if error is not None and not is_limit else None
        yield result

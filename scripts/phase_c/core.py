"""A compact system view with detailed evidence available via source_id."""
from collections import Counter, defaultdict

from phase_b.common import ROOT, read_json

from .distances import field

SCALARS = (
    'preferred_orbital_period_h', 'preferred_wd_spin_period_s',
    'preferred_ip_beat_period_s', 'preferred_radio_recurrence_period_s',
    'preferred_wd_mean_photospheric_field_mg', 'preferred_wd_polar_field_mg',
    'preferred_wd_local_emission_region_field_mg', 'preferred_radio_emission_region_field_gauss',
)


def products(systems, distances, coordinates, radio, xray, polarization, ledger):
    overrides = read_json(ROOT / 'data/phase-c-v1/curation_overrides.json')
    clock_overrides = overrides.get('clock_overrides', {})
    field_removals = {col: set(sids) for col, sids in overrides.get('field_removals', {}).items()}
    coord = {r['source_id']: r for r in coordinates if r['coordinate_product'] == 'sky_map'}
    by_radio, by_xray = defaultdict(list), defaultdict(list)
    pol = Counter(row['source_id'] for row in polarization)
    evidence = Counter(r['source_id'] for r in ledger)
    flux_available = {r['source_id'] for r in ledger
                      if r['public_property_group'] == 'X-ray flux' and
                      any(r[k] for k in ('value_numeric', 'lower_bound', 'upper_bound'))}
    aliases = []
    core = []
    for row in radio:
        by_radio[row['source_id']].append(row)
    for row in xray:
        by_xray[row['source_id']].append(row)
    for row in systems:
        sid = row['source_id']
        d, c = distances[sid], coord[sid]
        observations = by_radio[sid]
        lum = [r for r in observations if r['eligibility_status'] == 'eligible']
        xray_records = [r for r in by_xray[sid] if r['availability'] == 'available']
        for alias in dict.fromkeys(value.strip() for value in row['aliases'].split(';') if value.strip()):
            aliases.append({'source_id': sid, 'alias': alias, 'origin': 'v1.0.4 source summary'})
        scalars = {key: field(row[key]) for key in SCALARS}
        clk = clock_overrides.get(sid, {})
        for key in ('preferred_orbital_period_h', 'preferred_wd_spin_period_s',
                    'preferred_ip_beat_period_s', 'preferred_radio_recurrence_period_s'):
            if key in clk:
                scalars[key] = clk[key]
        for key, removed_sids in field_removals.items():
            if sid in removed_sids:
                scalars[key] = None
        orbital_prov = clk.get('orbital_period_provenance', 'measured' if scalars['preferred_orbital_period_h'] is not None else '')
        spin_prov = clk.get('wd_spin_period_provenance', 'measured' if scalars['preferred_wd_spin_period_s'] is not None else '')
        core.append({
            'source_id': sid, 'source_name': row['source_name'], 'gaia_dr3_id': row['gaia_dr3_id'],
            'catalog_class_code': row['catalog_class_code'], 'classification_labels': row['classification_labels'],
            'magnetic_subclass_or_status': row['magnetic_subclass_or_status'],
            'white_dwarf_host_confidence': row['white_dwarf_host_confidence'],
            'ra_deg': field(c['ra_deg']), 'dec_deg': field(c['dec_deg']),
            'coordinate_frame': c['frame'], 'coordinate_equinox': c['equinox'],
            'coordinate_epoch': c['reference_epoch'],
            'preferred_distance_pc': d['distance_pc'], 'distance_lower_pc': d.get('distance_lower_pc'),
            'distance_upper_pc': d.get('distance_upper_pc'), 'distance_status': d['distance_status'],
            'distance_method': d.get('distance_method'), 'distance_measurement_id': d['distance_measurement_id'],
            'distance_uncertainty_representation': d.get('distance_uncertainty_representation'),
            **scalars,
            'preferred_spin_orbit_beat_period_s': scalars['preferred_ip_beat_period_s'],
            'orbital_period_provenance': orbital_prov,
            'wd_spin_period_provenance': spin_prov,
            'radio_detection_labels': row['radio_detection_labels'],
            'has_radio_data': any(r['eligibility_status'] != 'unavailable' for r in observations),
            'has_radio_upper_limit': any(r['censoring'] == 'upper_limit' for r in observations),
            'has_eligible_radio_upper_limit': any(r['censoring'] == 'upper_limit' for r in lum),
            'has_absolute_radio_luminosity': any(r['distance_role'] == 'preferred' for r in lum),
            'has_reference_normalized_radio_luminosity': any(r['normalization_distance_pc'] for r in lum),
            'has_xray_data': sid in flux_available or bool(xray_records),
            'has_xray_luminosity_evidence': bool(xray_records),
            'has_xray_luminosity_at_adopted_distance': any(
                r['rescaling_status'] in ('rescaled', 'existing_retained') for r in xray_records),
            'recorded_radio_observation_count': int(row['radio_observation_count']),
            'eligible_radio_luminosity_record_count': len(lum),
            'eligible_radio_group_count': len({r['observation_group_id'] for r in lum}),
            'recommended_radio_representative_count': sum(r['recommended_group_representative'] for r in lum),
            'available_xray_luminosity_record_count': len(xray_records),
            'polarization_record_count': pol[sid], 'ledger_measurement_count': evidence[sid],
        })
    return core, aliases

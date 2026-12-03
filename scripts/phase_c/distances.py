"""Use the frozen selections plus the approved Phase C distance decisions."""
from collections import defaultdict

from phase_b import dr2
from phase_b.common import PHASE, read_json

APPROVED = {
    'M04418': 'Prefer the spectroscopic/SED solution over the weak, prior-sensitive Gaia constraint. '
              'Reported offsets do not include all possible binary-model systematics.',
    'M04669': 'Adopt the two-component WD/donor SED fit. The nearby Gaia candidate and blended '
              'photometry qualify the association and the fit; WD and donor model assumptions remain.',
    'M03659': 'Adopt audited Gaia EDR3 Bailer-Jones geometric posterior (RUWE 0.976; counterpart residual 0.009 arcsec).',
    'M07093': 'Adopt audited Gaia EDR3 Bailer-Jones geometric posterior (RUWE 1.100; literature-confirmed optical counterpart).',
    'M04045': 'Adopt audited Gaia EDR3 Bailer-Jones geometric posterior (RUWE 0.977; counterpart residual 0.011 arcsec).',
    'M05315': 'Adopt audited Gaia EDR3 Bailer-Jones geometric posterior (RUWE 1.069; counterpart residual 0.008 arcsec).',
}
REPLACEMENTS = {
    'GLEAM-X J0704-37': 'M04418',
    'ASKAP J174508.9-505149': 'M04669',
    'IX Vel': 'M03659',
    'J191213.72-441045.1': 'M07093',
    'V1084 Her': 'M04045',
    'VV Pup': 'M05315',
}
NO_DISTANCE = {
    'ASKAP J144834-685644': 'No secure Gaia counterpart; distance bounds and scenarios are companion-model conditional.',
    'GPM J071507-114153': 'Gaia position-only solution; YMW16 and NE2001 DM distances are model dependent.',
    'CM Phe': 'Gaia EDR3 geometric posterior (308.4 pc) used in CMD snapshot is withheld from preferred luminosity distances pending binary photocenter review (Gaia DR3 RUWE 1.626).',
    'V347 Pup': 'Gaia EDR3 geometric posterior (290.3 pc) used in CMD snapshot is withheld from preferred luminosity distances pending binary photocenter review (Gaia DR3 RUWE 1.515).',
}
ALTERNATIVES = {'ILT J1101+5521': 'M04296', 'GLEAM-X J0704-37': 'M04422'}


def field(value):
    return float(value) if value not in ('', None) else None


def quoted_interval(record, value, multiplier=1):
    low, high, minus, plus = (field(record[k]) for k in (
        'lower_bound', 'upper_bound', 'error_minus', 'error_plus'))
    if low is not None:
        low *= multiplier
    elif value is not None and minus is not None:
        low = value - multiplier * minus
    if high is not None:
        high *= multiplier
    elif value is not None and plus is not None:
        high = value + multiplier * plus
    return low, high


def distance_evidence(m):
    multiplier = 1000 if m['unit'] == 'kpc' else 1
    value = field(m['value_numeric'])
    if value is not None:
        value *= multiplier
    low, high = quoted_interval(m, value, multiplier)
    text = (m['parameter'] + ' ' + m['method'] + ' ' + m['assumption']).lower()
    if 'conditional' in m['parameter']:
        kind = 'conditional'
    elif 'geometric' in text or 'posterior' in m['uncertainty_convention'].lower():
        kind = 'posterior_inferred'
    elif any(token in text for token in ('model', 'sed', 'ne2001', 'ymw16')):
        kind = 'model_dependent'
    elif 'assum' in text or 'working distance' in text:
        kind = 'assumed'
    else:
        kind = 'see_evidence'
    convention = m['uncertainty_convention']
    uncertainty = 'not_reported'
    if low is not None or high is not None:
        uncertainty = 'posterior_quantiles' if kind == 'posterior_inferred' else 'reported_endpoints_or_offsets'
        if low is None or high is None:
            uncertainty = 'one_sided_bound'
    return {
        'source_id': m['source_id'], 'distance_measurement_id': m['measurement_id'],
        'distance_pc': value, 'distance_lower_pc': low, 'distance_upper_pc': high,
        'distance_uncertainty_representation': uncertainty, 'distance_uncertainty_convention': convention,
        'distance_kind': kind, 'distance_method': m['method'],
        'distance_reference_keys': m['reference_key'], 'distance_assumptions': m['assumption'],
        'distance_evidence_location': m['location'], 'original_distance_text': m['value_text'],
        'original_distance_limit_type': m['limit_type'],
    }


def products(systems, ledger, cmd):
    reviewed = dr2.provenance()
    prior_scale = read_json(PHASE / 'dr2_provenance.json')['prior_scale']
    evidence = {m['measurement_id']: {**distance_evidence(m), **reviewed.get(m['measurement_id'], {})}
                for m in ledger if m['measurement_id'] != prior_scale
                and m['unit'] in ('pc', 'kpc') and 'distance' in m['parameter'].lower()}
    grouped = defaultdict(list)
    for row in evidence.values():
        grouped[row['source_id']].append(row)
    preferred = {}
    for s in systems:
        sid, name = s['source_id'], s['source_name']
        original_ids = s['distance_measurement_ids']
        new_id = REPLACEMENTS.get(name)
        mid = new_id or original_ids
        if mid:
            record = dict(evidence[mid])
            if record['source_id'] != sid or not record['distance_pc'] or record['distance_pc'] <= 0:
                raise ValueError(f'Invalid distance input {mid} for {sid}')
            if not new_id:
                # Retain the exact catalog scalar and its documented uncertainty.
                record['distance_pc'] = field(s['preferred_distance_pc'])
                for key, old in (('distance_lower_pc', 'distance_lower_bound_pc'),
                                 ('distance_upper_pc', 'distance_upper_bound_pc')):
                    if s[old]:
                        record[key] = field(s[old])
                record['distance_uncertainty_convention'] = (
                    s['distance_uncertainty_convention'] or record['distance_uncertainty_convention'])
        else:
            record = {'source_id': sid, 'distance_measurement_id': '', 'distance_pc': None}
        cmd_row = cmd[sid]
        cmd_distance = field(cmd_row['distance_pc']) if cmd_row['included'] == 'true' else None
        if name == 'ASKAP J174508.9-505149':
            counterpart = 'Radio/optical assignment favors Gaia 4032; nearby Gaia source and blended BP/RP qualify the SED.'
        elif name == 'GLEAM-X J0704-37':
            counterpart = 'Optical WD+M-dwarf counterpart; low-significance parallax and prior-sensitive geometric posterior.'
        else:
            counterpart = s['gaia_match_status']
        preferred[sid] = {
            'source_name': name, **record, 'distance_status': 'preferred' if mid else 'withheld',
            'adoption_rationale': APPROVED.get(mid, s['distance_status'] if mid else ''),
            'counterpart_qualification': counterpart,
            'baseline_distance_pc': field(s['preferred_distance_pc']),
            'baseline_distance_measurement_ids': original_ids,
            'alternative_distance_count': sum(x['distance_measurement_id'] != mid for x in grouped[sid]),
            'missing_distance_reason': '' if mid else NO_DISTANCE.get(name, s['distance_status']),
            'cmd_distance_pc': cmd_distance,
            'cmd_distance_measurement_ids': cmd_row['distance_measurement_ids'],
            'cmd_distance_relationship': (
                'cmd_excluded' if cmd_distance is None else
                'same_scalar' if cmd_distance == record['distance_pc'] else 'separate_cmd_adoption'
            ),
        }
    for row in evidence.values():
        adopted = preferred[row['source_id']]
        row['distance_status'] = ('preferred_input' if adopted['distance_measurement_id'] ==
                                  row['distance_measurement_id'] else 'alternative_evidence')
    return preferred, evidence

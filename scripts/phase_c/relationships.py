"""Identify shared radio inputs without treating an observing group as an independent draw."""
from collections import Counter, defaultdict
import re

from phase_b.common import ids

# Same physical measurement, with a preferred primary or catalog representative.
REUSED = {
    'M00552': 'M00551', 'M00553': 'M00551', 'M02365': 'M02363',
    'M01987': 'R0024', 'M02802': 'R0038',
    'M03147': 'R0044',
}

ILT = {
    'R0078': '', 'R0078:1s': 'R0078:pulse3',
    'R0078:pulse1': 'L259781', 'R0078:pulse2': 'L801324', 'R0078:pulse3': 'L801324',
    'R0078:pulse4': 'L801338', 'R0078:pulse5': 'L801366',
    'R0078:pulse6': 'L801380', 'R0078:pulse7': 'L801380',
}
ISO_DATE = re.compile(r'\b\d{4}-\d{2}-\d{2}\b')
SEMESTER = re.compile(r'\b(?:20)?(1[358][AB])\b')
SUBSAMPLE = re.compile(r'subband|inband|time_bin|time_resolved|_epoch\d+_segment')
SECONDARY = re.compile(r'compil|secondary|vizier|abstract|as quoted', re.I)


def relations(radio, ledger):
    measurements = {}
    for row in radio:
        if row['record_origin'] == 'observation_summary':
            for mid in ids(row['measurement_ids']):
                if row['record_id'] not in ('R0078', 'R0079', 'R0083'):
                    measurements[mid] = row['record_id']
    rows = {r['record_id']: r for r in radio}
    result = {}
    for rid, row in rows.items():
        mids = ids(row['measurement_ids'])
        primary = next((mid for mid in mids if ledger[mid]['value_numeric'] or ledger[mid]['upper_bound']), '')
        if rid in ('R0078', 'R0078:1s') or rid.startswith('R0078:pulse'):
            primary = mids[-1]
        if rid == 'R0056':
            primary = 'M03710'
        if rid in ('R0079', 'R0083'):
            primary = ''
        original = ledger.get(primary, {})
        refs = ids(original.get('reference_key') or row['reference_keys'])
        ref = refs[0] if refs else 'unreferenced'
        context = original.get('epoch_or_state', '') or row['time_original_text']
        parameter = original.get('parameter', '')
        duplicate = REUSED.get(rid, measurements.get(rid, rid))
        sid = row['source_id']
        date = ISO_DATE.search(context)
        semester = SEMESTER.search(context)
        mjd = re.search(r'\bMJD\s+(\d{5}(?:\.\d+)?)', context, re.I)
        obs_number = re.search(r'\bObs\.?\s*(?:ID\s+)?(\d+)\b', original.get('location', '') + ' ' + context, re.I)
        context_label = row['time_iso'][:10] or (date[0] if date else '')
        if ref == 'Coppejans+16' and obs_number:
            context_label = 'obs' + obs_number[1]
        elif ref == 'Russell+16' and mjd:
            context_label = 'mjd' + mjd[1]
        elif not context_label and mjd and row['scope'] != 'individual_burst':
            context_label = 'mjd' + mjd[1]
        elif not context_label and semester:
            context_label = 'semester' + semester[1]
        role, status = 'measurement', 'observation_context_identified' if context_label else 'epoch_unresolved'
        parent = ''
        if rid in ILT:
            context_label = ILT[rid] or 'pulse_ensemble'
            if rid == 'R0078:1s':
                context_label = 'L801324'
                parent = 'R0078:pulse3'
                role, status = 'same_pulse_reimaging', 'shared_input'
            elif rid != 'R0078':
                parent = 'R0078'
                role, status = 'individual_pulse', 'nested_in_ensemble'
            else:
                role, status = 'aggregate', 'shared_input'
        elif row['scope'] == 'pulse_ensemble':
            role, status = 'aggregate', 'shared_input'
            context_label = 'sampled_pulses'
        elif row['scope'] == 'individual_burst':
            role, status = 'individual_burst', 'within_observation'
        elif rid == 'M03472' or SUBSAMPLE.search(parameter) or 'combined' in context.lower() or 'subband' in original.get('method', '').lower():
            role, status = 'subsample_or_aggregate', 'shared_input'
        elif SECONDARY.search(parameter + ' ' + original.get('method', '') + ' ' + ref):
            role, status = 'secondary_representation', 'independence_unresolved'
        elif ref == 'Mason+24_ARUMa':
            status = 'epoch_unresolved'
        if duplicate != rid:
            role, status, parent = 'repeated_representation', 'shared_input', duplicate
        # Keep unidentified epochs in a conservative literature bucket; do not infer that
        # each entry in a paper is independent or that the bucket is one physical exposure.
        group = f'{sid}/{ref}/{context_label or "epoch-unresolved"}'
        result[rid] = {
            'record_id': rid, 'source_id': sid, 'primary_measurement_id': primary,
            'equivalence_group_id': 'EQ:' + duplicate, 'observation_group_id': 'OBS:' + group,
            'parent_record_id': parent, 'relationship_role': role, 'independence_status': status,
            'observation_context': context_label, 'primary_reference_key': ref if refs else '',
            'input_measurement_ids': row['measurement_ids'],
        }
    for rid, row in result.items():
        if row['relationship_role'] == 'repeated_representation':
            primary = result[row['parent_record_id']]
            if primary['source_id'] != row['source_id']:
                raise ValueError(f'Cross-source equivalence for {rid}')
            row['observation_group_id'] = primary['observation_group_id']
    return result


def default_selection(luminosities):
    """One deterministic representative of each qualified observing group at most."""
    candidates = defaultdict(list)
    for row in luminosities:
        if row['eligibility_status'] != 'eligible' or row['time_qualification']:
            continue
        if row['relationship_role'] in ('measurement', 'individual_pulse', 'individual_burst') and row[
            'independence_status'
        ] not in ('epoch_unresolved', 'independence_unresolved'):
            candidates[row['observation_group_id']].append(row)
    for group in candidates.values():
        # Never prioritize by brightness. Prefer a full-image continuum measurement over
        # a time/subband value, then prefer the original catalog observation ID.
        winner = min(group, key=lambda r: (
            r['emission_category'] != 'continuum', not bool(r['observation_id']), r['radio_record_id']
        ))
        winner['recommended_group_representative'] = True
    sizes = Counter(row['observation_group_id'] for row in luminosities)
    for row in luminosities:
        row['rows_per_observation_group'] = sizes[row['observation_group_id']]

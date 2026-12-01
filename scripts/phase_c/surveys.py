"""Conservative program links based on identified observational provenance."""
from phase_b.common import ids

PRIMARY = {
    'Barrett+20': 'barrett_vla_mcv',
    'Hewitt+20': 'hewitt_thunderkat',
    'Coppejans+15': 'coppejans_novalikes',
    'Coppejans+16': 'coppejans_dwarf_novae',
    'Ridder+25_QSVir': 'ridder_qs_vir',
    'Ridder+26_Broadband': 'ridder_broadband',
    'McSweeney+26_GPMJ0715_data': 'mcsweeney_pulses',
}
SPECIAL = {
    'R0081': 'rose_racs_mid', 'R0097': 'anumar_emu', 'M04481': 'hurley_walker_uhf_followup',
}


def products(radio, rows, ledger, programs):
    result = []
    for row in radio:
        rid = row['radio_record_id']
        m = ledger.get(row['primary_measurement_id'], {})
        refs = ids(row['reference_keys'])
        if m.get('reference_key'):
            refs = list(dict.fromkeys([*ids(m['reference_key']), *refs]))
        context = ' '.join((row['epoch_text'], m.get('method', ''), m.get('epoch_or_state', '')))
        if row['relationship_role'] == 'repeated_representation':
            primary = rows[row['parent_record_id']]
            refs = list(dict.fromkeys([*ids(primary['reference_keys']), *refs]))
        candidates = list(dict.fromkeys(PRIMARY[ref] for ref in refs if ref in PRIMARY))
        program = SPECIAL.get(rid, '')
        if not program:
            if rid.startswith('R0078'):
                program = 'deruiter_lofar'
            elif row['scope'] == 'individual_burst' and 'Anumarlapudi+25' in refs:
                program = 'anumar_burst_study'
            elif 'Ridder+23' in refs and 'VLASS' in context and not candidates:
                program = 'ridder_vlass'
            elif len(candidates) == 1:
                program = candidates[0]
        secondary = [ref for ref in refs if ref == 'Ridder+23' and program != 'ridder_vlass']
        status = ('secondary_republication' if row['relationship_role'] in (
            'secondary_representation', 'repeated_representation') else
            'primary_with_compilation_citation' if program and secondary else
            'secondary_compilation_only' if secondary else 'primary' if program else 'program_unresolved')
        detection = row['publication_detection_status']
        if row['censoring'] == 'upper_limit' and detection == 'unknown' and rid in ('M04481', 'M06286', 'M06021'):
            detection = 'non_detection'
        result.append({
            'radio_record_id': rid, 'source_id': row['source_id'],
            'observation_group_id': row['observation_group_id'], 'program_id': program,
            'program_link_status': 'established' if program else 'unknown_or_unmapped',
            'provenance_role': status, 'reference_keys': '; '.join(refs),
            'secondary_compilation_reference_keys': '; '.join(secondary),
            'publication_detection_status': detection, 'censoring': row['censoring'],
            'frequency_ghz': row['frequency_ghz'], 'frequency_low_ghz': row['frequency_low_ghz'],
            'frequency_high_ghz': row['frequency_high_ghz'],
            'selection_qualification': programs[program]['target_selection'] if program else '',
        })
    return [{'program_id': key, **value} for key, value in programs.items()], result

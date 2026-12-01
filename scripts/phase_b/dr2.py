"""Source-backed interpretations of the reviewed DR2 records."""
import json

from .common import PHASE, read_json


def provenance():
    spec = read_json(PHASE / 'dr2_provenance.json')
    mode = {
        'distance_uncertainty_representation': 'highest_density_interval',
        'distance_uncertainty_convention': 'Posterior mode and 68% highest-density interval',
        'distance_method': 'Bailer-Jones Gaia DR2 geometric posterior (r_est)',
        'distance_evidence_location': 'GAVO gdr2dist.main / VizieR I/347: r_est, r_lo, r_hi (result_flag=1)',
    }
    return {
        **{mid: mode for mid in spec['posterior_mode']},
        spec['prior_scale']: {
            'distance_method': 'DR2 distance-prior scale length (r_len)',
            'distance_evidence_location': 'GAVO gdr2dist.main / VizieR I/347: r_len',
        },
        spec['literature_quote']: {
            'distance_kind': 'literature_quoted',
            'distance_method': 'Wörpel et al. (2020) literature-quoted distance',
            'distance_evidence_location': spec['literature_location'],
        },
    }


def corrections(ledger):
    spec = read_json(PHASE / 'dr2_provenance.json')
    for mid, fields in provenance().items():
        original = ledger[mid]
        membership = original['source_membership']
        if mid in spec['posterior_mode']:
            after = ('DR2 posterior mode (r_est) with a 68% highest-density interval (r_lo, r_hi). '
                     'Numeric values unchanged.')
            if membership.startswith('Excluded'):
                after += ' Excluded counterpart evidence, outside member distance selections.'
            rationale = 'Exact-source match with result_flag=1 in the Bailer-Jones DR2 catalog.'
        elif mid == spec['prior_scale']:
            after = f"{original['value_numeric']} pc is the DR2 distance-prior scale length (r_len)."
            rationale = 'The exact-source value is r_len and is ineligible as an alternative distance.'
        else:
            after = f"Literature-quoted {original['value_numeric']} ± {original['error_plus']} pc from Wörpel et al. Table 1."
            rationale = 'Retain the literature quotation and its uncertainty convention as reported.'
        location = fields['distance_evidence_location']
        yield {
            'record_id': mid,
            'issue_nature': 'confirmed_scientific_or_ingestion_defect',
            'before': json.dumps({key: original[key] for key in
                                  ('parameter', 'method', 'uncertainty_convention', 'location')},
                                 ensure_ascii=False),
            'after': json.dumps({'interpretation': after, **fields}, ensure_ascii=False),
            'reference_keys': original['reference_key'],
            'evidence_location': f"{location} · {spec['literature_url'] if mid == spec['literature_quote'] else spec['dataset_url']}",
            'rationale': rationale,
            'products': 'distance_evidence.csv; correction_register.csv; website evidence',
            'regression': 'test_scoped_release.py:DR2Provenance',
        }

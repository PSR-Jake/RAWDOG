"""Seven small research exercises using generated RAWDOG products."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / 'data/phase-c-v1/generated'
B = ROOT / 'data/phase-b-v1/generated'
FROZEN = ROOT / 'data/v1.0.4'


def read(directory, filename):
    # Keep 19-digit Gaia identifiers intact even if some systems lack counterparts.
    return pd.read_csv(directory / filename, dtype={'source_id': 'string', 'gaia_dr3_id': 'string'})


def show(title, frame, columns, maximum=8):
    print(f'\n{title} ({len(frame)} records)')
    print(frame[columns].head(maximum).to_string(index=False))


def main():
    radio = read(P, 'radio_luminosities.csv')
    default = read(P, 'radio_analysis_sample.csv')
    alternatives = read(P, 'radio_alternative_distances.csv')
    xray = read(P, 'xray_luminosities.csv')
    dist = read(P, 'adopted_distances.csv')
    core = read(P, 'rawdog_systems_core.csv')

    names = ['AR Sco', 'AE Aqr', 'AR UMa', 'AM Her', 'QS Vir']
    targets = radio[radio.source_name.isin(names) & radio.eligibility_status.eq('eligible')]
    ids = ['R0076', 'R0041', 'R0018', 'R0032', 'R0088']
    expected = [6.254e26, 4.932e26, 4.518e25, 1.776e25, 5.586e24]
    named = targets.set_index('radio_record_id').loc[ids].reset_index()
    for actual, prior in zip(named.nu_lnu_value_erg_s, expected, strict=True):
        assert abs(actual / prior - 1) < 0.001
    show('A. Source-level radio luminosities, audit fixtures', named, [
        'radio_record_id', 'source_name', 'statistic', 'frequency_ghz', 'distance_pc',
        'epoch_text', 'lnu_value_erg_s_hz', 'nu_lnu_value_erg_s', 'censoring'])
    print(targets.groupby('source_name').size().to_string())

    # Compare covered-band continuum only. Nominal and effective frequencies are still
    # distinguishable, and activity state/survey selection can remain heterogeneous.
    comparable = default[
        default.emission_category.eq('continuum') &
        default.frequency_ghz.between(1, 10) &
        default.lnu_value_erg_s_hz.notna() & default.censoring.eq('none') &
        default.publication_detection_status.eq('detection')
    ]
    show('B. Distinct context representatives, continuum, 1–10 GHz', comparable, [
        'source_name', 'frequency_ghz', 'frequency_reference_type', 'emission_state',
        'lnu_value_erg_s_hz', 'observation_group_id'])

    pulses = radio[radio.eligibility_status.eq('eligible') &
                   radio.emission_category.isin(['pulse', 'burst', 'maximum_pulse'])]
    show('C. Pulsed examples with snapshot scale and sample size',
         pulses[pulses.source_name.str.startswith(('ILT', 'GPM'))], [
             'radio_record_id', 'statistic', 'integration_s', 'event_count', 'frequency_ghz',
             'distance_pc', 'lnu_value_erg_s_hz', 'lnu_value_at_1kpc_erg_s_hz'], 14)
    gpm = pulses[pulses.source_name.str.startswith('GPM')]
    assert len(gpm) == 4 and gpm.distance_pc.isna().all() and gpm.lnu_value_at_1kpc_erg_s_hz.notna().all()

    # Exact-key pairing illustrates coverage. This does not establish simultaneous
    # observations or a joint detection. Epoch and state remain in separate columns.
    r = targets[['source_id', 'radio_record_id', 'emission_category', 'time_iso', 'frequency_ghz',
                 'lnu_value_erg_s_hz', 'distance_measurement_id']]
    x = xray[xray.rescaling_status.isin(['rescaled', 'existing_retained'])][[
        'source_id', 'measurement_id', 'original_epoch_or_state', 'energy_low_kev', 'energy_high_kev',
        'at_adopted_value_erg_s', 'preferred_distance_measurement_id']]
    matched = r.merge(x, on='source_id')
    show('D. Radio/X-ray record pairs by system; epochs can differ', matched, list(matched.columns))

    # Marginal signals and uncertain publication status are excluded from these positive detections.
    detections = default[default.publication_detection_status.eq('detection') & default.censoring.eq('none')]
    upper = radio[radio.eligibility_status.eq('eligible') & radio.censoring.eq('upper_limit')]
    missing = radio[radio.eligibility_status.eq('unavailable')]
    assert upper.lnu_value_erg_s_hz.isna().all() and missing.flux_limit_ujy.isna().all()
    print(f'\nE. {len(detections)} published detection representatives; {len(upper)} eligible upper-limit rows; '
          f'{len(missing)} unavailable normalized rows.')
    show('Ledger-only censored records', upper[upper.radio_record_id.isin(['M06021', 'M06286'])],
         ['radio_record_id', 'censoring', 'flux_limit_ujy', 'lnu_limit_erg_s_hz'])

    sensitivity_ids = ['M04481', 'R0078:pulse3', 'R0081']
    comparison = radio[radio.radio_record_id.isin(sensitivity_ids)].merge(
        alternatives[['radio_record_id', 'distance_pc', 'distance_measurement_id', 'lnu_value_erg_s_hz',
                      'lnu_limit_erg_s_hz']], on='radio_record_id', how='left', suffixes=('_preferred', '_alternative'))
    show('F. Preferred vs. separate distance routes', comparison, [
        'radio_record_id', 'source_name', 'distance_pc_preferred', 'distance_pc_alternative',
        'lnu_value_erg_s_hz_preferred', 'lnu_value_erg_s_hz_alternative',
        'lnu_limit_erg_s_hz_preferred', 'lnu_limit_erg_s_hz_alternative'])
    assert dist.loc[dist.source_name.str.startswith('GLEAM-X'), 'distance_measurement_id'].tolist() == ['M04418']

    # Use the core source_id and the ledger, without opening the legacy wide summary.
    sid = core.loc[core.source_name.eq('AR Sco'), 'source_id'].item()
    ledger = read(FROZEN, 'rawdog_measurements.csv')
    source = ledger[ledger.source_id.eq(sid)]
    timing = source[source.parameter.str.contains('period', case=False, na=False)]
    pol = read(B, 'polarization_measurements.csv')
    refs = read(FROZEN, 'rawdog_references.csv')
    keys = source.reference_key.dropna().str.split(';').explode().str.strip().unique()
    print(f'\nG. AR Sco. Timing {len(timing)}, radio {int(radio.source_id.eq(sid).sum())}, '
          f'X-ray {int(xray.source_id.eq(sid).sum())}, polarization {int(pol.source_id.eq(sid).sum())}, '
          f'bibliographic keys {int(refs.key.isin(keys).sum())}.')
    show('AR Sco selected timing evidence', timing, ['measurement_id', 'parameter', 'value_numeric', 'unit'])


if __name__ == '__main__':
    main()

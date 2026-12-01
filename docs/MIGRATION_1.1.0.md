# Migrate RAWDOG v1.0.4 analyses to the v1.1.0

This release adds normalized and derived views. Existing v1.0.4 files, IDs, columns and checksums stay historically valid. Legacy display columns describe the released snapshot. Use typed v1.1.0 fields for new scientific comparisons.

| Existing use | Candidate migration |
|---|---|
| `data/v1.0.4/rawdog_source_summary.csv` | Keep this 210-field overview or use `data/phase-c-v1/generated/rawdog_systems_core.csv` for the 43-column view. Join by `source_id`. Gaia numbers remain strings. |
| `data/v1.0.4/rawdog_radio_observations.csv` | Keep R IDs, including R0097 and R0098, which share a historical row number. Join the Phase B normalized rows by `observation_id` where available. Qualified and ledger-only observations use `record_id`. R0080 was withdrawn before v1.0.4 and remains retired. |
| Radio flux fields or formatted summary | Select `observable`, `statistic`, `scope`, `unit`, and `censoring` in `radio_measurements.csv`. R0081 is 22.9 mJy beam⁻¹ at 1.365 GHz. The adopted intensity conversion is separate. R0078 is image pulse evidence and R0098–R0101 are sampled maxima. |
| Used peak, limit, or significance text as numeric flux | Select reported detection, publication statistic, evidence class, luminosity eligibility and limits separately. Compilation uncertainty floors are distinct from original errors. V603 peaks preserve per-beam units. |
| X-ray display evidence | Use the standardized `xray_measurements.csv` and the distance-evaluated `xray_luminosities.csv` by `measurement_id`. M07159 uses scaled linear units and M06586 originates in log space. Preserve energy bounds, model, absorption, censoring and original units. |
| Historical preferred distances | GLEAM-X uses M04418 at 380 pc rather than the M04422 geometric estimate. ASKAP J1745 gains M04669 at 322 pc; ILT keeps M04294 with M04296 as an alternate. ASKAP J1448 and GPM have no preferred distance. Historic CMD choices are separate. |
| A single flux-to-luminosity expression | Use the measured `flux_density` or scientifically eligible converted image peak. Use Lν and νLν from their qualified columns. Route unknown-distance systems to `_at_1kpc_` columns. Match alternatives to `default_product_id` and keep context IDs to avoid duplicate counting. |
| System-filtered website CSV | System exports remain per-source. Radio, polarization, X-ray and direct-flux explorers export the actual measurement subset with every field. The historical 210-field export remains at `?catalog=v1.0.4`. |

Source-backed changes also correct the Hewitt setup and YZ Cnc and SU UMa observation dates, retain publish-versus-compilation errors for SU UMa and SS Cyg, and restore missing interpretation of the 0.3–10 keV V341 Ara evidence. See the file that lists the 40 correction entries. [Correction register](../data/phase-b-v1/generated/correction_register.csv)

```python
from pathlib import Path
import pandas as pd

data = Path("data/phase-c-v1/generated")
systems = pd.read_csv(data / "rawdog_systems_core.csv", dtype={"source_id": str, "gaia_dr3_id": str})
radio = pd.read_csv(data / "radio_luminosities.csv", dtype={"source_id": str})
xray = pd.read_csv(data / "xray_luminosities.csv", dtype={"source_id": str})

askap = systems.loc[systems.source_id.eq("gaia-dr3:5946454415417964032")]
j1745 = radio.merge(askap[["source_id", "preferred_distance_pc"]], on="source_id")
print(j1745.loc[j1745.radio_record_id.eq("R0081"),
                ["radio_record_id", "observable", "lnu_value_erg_s_hz", "preferred_distance_pc"]])
print(xray.loc[xray.measurement_id.isin(["M06052", "M06053"]),
               ["measurement_id", "observation_group_id", "derivation_route", "at_adopted_value_erg_s"]])
```

YZ Cnc M06052 rescales rounded published luminosity and M06053 uses the existing direct model-flux calculation. They share an input context. See the [analysis examples](../examples/phase_c_usage.py) for frequency, upper-limit, pulse, alternate-distance and unknown-distance workflows. [Candidate documentation](RELEASE_CANDIDATE.md) · [Historical version history](RELEASE_NOTES.md)

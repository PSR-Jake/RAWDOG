# RAWDOG Phase B implementation report

**30 November 2026 · Development branch `codex/rawdog-phase-b`**

Phase B adds typed radio, polarization, X-ray, and coordinate views to the frozen v1.0.4 evidence. The development preview uses the same corrected projection for the main table and source details. The original v1.0.4 tables, source bundles, identifiers and archive retain their original bytes. The schema, tests and dataproducts are ready for maintainer review before Phase C.

The development branch starts at web r26 commit `db9d84e54ea9144ffc684575b5e8ca42854d1665`. The catalog archive baseline is tag v1.0.4 at `89c251b499a5bc1266aacd5d7be92fcfd0fc6669`. The [Phase A audit](https://chatgpt.com/library?file_id=libfile_9f85272202088191b3e2abfd3f7dab1b&account_id=personal) supplies the correction policy and baseline. Git transport in the implementation environment lacks GitHub write authentication, so the review delivery uses the local branch and a verified incremental Git bundle.

## Catalog comparison

| Quantity | v1.0.4 | Phase B |
|---|---:|---:|
| Member systems | 59 | 59 |
| Stable radio observation IDs | 100 | 100 |
| Original evidence IDs | 7,219 | 7,219 |
| Original member evidence IDs | 7,145 | 7,145 |
| Excluded-counterpart evidence IDs | 74 | 74 |
| Bibliographic reference keys and manifest IDs | 672 each | 672 each |
| Historical review items | 323, including 315 open | 323, including 315 open |
| Selected catalog distances | 50 | 50 |
| X-ray luminosity/status IDs | 58, 52 available across 26 systems | Same IDs, availability and system coverage |
| Typed radio rows | — | 353, comprising 100 summary rows, 245 ledger projections and 8 compound LOFAR extractions |
| Typed polarization rows | — | 628, including 3 individual limits projected from one ILT ledger entry |
| Typed coordinate rows | — | 175, comprising 59 sky, 59 table and 57 released epoch-2000 positions |
| Development correction entries | — | 40, shown alongside the 323 historical items without changing their original state |

Projection counts measure generated rows. Several rows can describe the same observation or a shared input. The eight LOFAR extractions comprise a separate 1 s peak and seven pulse contexts, one with a withheld scalar. The 628 polarization rows include text-only provenance where the ledger cannot support a numeric value. [Phase B data dictionary](docs/PHASE_B_DATA_DICTIONARY.md)

## Review response

The [correction register](data/phase-b-v1/generated/correction_register.csv) gives each affected record’s previous and corrected columns as JSON, cited evidence location, scientific rationale, generated products and regression suite. There are 24 radio summary projection changes and 16 X-ray normalizations, provenance corrections or clarifications in that register. The scientific ledger remains recoverable in the frozen release.

| Audit finding | Affected IDs | Implemented modification | Evidence | Validation | Remaining limitation |
|---|---|---|---|---|---|
| J1745 discovery image quantity and setup | R0081, M04740 | Replaced the preview’s point-flux representation with a continuum image peak of 22.9 ± 2.3 mJy beam⁻¹. Recorded 1.365 GHz, 288 MHz and the explicitly derived 1.221–1.509 GHz nominal endpoints. | [Rose et al., Extended Data Table 1 and RACS-mid methods](https://www.nature.com/articles/s41550-026-02882-x) | Pass. CSV, JSON, rendered preview row and source dialog agree. | Good-channel coverage and any conversion to source flux density require separate evidence. |
| Hewitt frequency provenance | R0046, R0051, R0052, R0056, R0061, R0066, R0067, R0071, R0072, R0073 | Tagged the primary 1.284 GHz center and 856 MHz bandwidth on these ten observations. Retained Ridder’s ranges under secondary-compilation fields. | [Hewitt et al., §3 and Tables 2–3](https://arxiv.org/abs/2006.07918) · [Ridder et al., Table 4](https://arxiv.org/abs/2303.01438) | Pass. Exact Hewitt ID set, range provenance and exclusion of other MeerKAT records checked. | Neither nominal endpoints nor compilation ranges establish the effective or usable bandwidth. |
| Conflicting calendar dates | R0054, R0055, R0057, R0058, M06019, M06020, M06152, M06159, M06164, M06165 | The normalized and preview forms use the published start MJD and corrected UTC date. The ledger retains its original epoch text. Full-band setup follows Table 2. | [Coppejans et al. 2016, Table 2](https://arxiv.org/abs/1608.06295) | Pass. Decimal MJD conversion independently agrees with Astropy for all four values. The last decimal place is 0.00001 d. | UTC calendar interpretation is documented for these observing-log MJDs. |
| Image brightness and two V1084 Her epochs | R0049/R0050, R0062/R0063, R0065, R0068/R0069, R0083 | Restored per-beam units to all eight Coppejans Table 3 summaries. An RMS value sits beside each V1084 Her threshold. R0083 now links to M04100 and M04023 as support for obs. 2. R0065 retains M04095 for obs. 1. | [Coppejans et al. 2015, Tables 2–3 and footnote d](https://arxiv.org/abs/1506.00003) | Pass. The distinct 10.2 and 11.4 µJy beam⁻¹ upper limits and 3.4 and 3.8 µJy beam⁻¹ RMS values are checked. | Obs. 2 has no dedicated historical threshold ID. Its literature value and supporting links remain explicit. |
| GPM group maxima | R0098–R0101, M07333–M07336 | Generated maximum fitted pulse peaks in flux-density units with original Jy, exact ECSV frequency, peak observation ID, ToA and contributing count. | [McSweeney et al., authors’ toas.ecsv](https://zenodo.org/records/21386095) | Pass. Verified dataset SHA-256 and independently grouped the authors’ table. | The peak fits have no uncertainty column. Group maxima are sample-dependent. |
| ILT image peaks and J1912 envelope | R0078/M04345–M04350, R0077/M07166 | Distinguished the 8 s detected pulse range, individual pulse contexts, and 431 mJy beam⁻¹ 1 s peak. J1912 remains an approximate detected 2 s image envelope, with a distinct 2–15 mJy beam⁻¹ range. | [de Ruiter et al., Fig. 1, Extended Data Table 1 and Methods](https://arxiv.org/abs/2408.11536) · [Pelisoli et al., Fig. 1 and radio methods](https://arxiv.org/abs/2306.09272) | Pass. Image units, range, detected/censored status and resolutions verified. | L801380’s second peak is 123 ± 7 mJy beam⁻¹ in the preprint table. M04350 transcribes 13 ± 7. The journal table could not be independently resolved and that scalar remains withheld. |
| ASKAP J1448 continuum and bursts | R0097/M07199, M07200 and other Table B1 records | Preserved the EMU continuum discovery result, its page-cited evidence and documented evidence-label rationale. Individual burst Stokes I and polarization have separate typed records. | [Anumarlapudi et al., §2.1, Table 1 and Table B1](https://arxiv.org/abs/2507.13453) · [v1.0.4 addition notes](data/v1.0.4/addition_notes.json) | Pass. The 0.76 ± 0.04 mJy discovery result and distinct first 6.27 mJy burst value checked. | Burst and continuum intensity are different observing scopes. |
| Detection evidence versus uncertainty ratio | R0044/M03127, R0040/M02999, R0017/M01417, plus 41 other Barrett observations | Structured the publication’s composite statistic with its definition and qualifier. Preserved the RAWDOG evidence label, flagged missing historical rationale, and generated an independent flux-to-uncertainty ratio from a compatible original scalar error. | [Barrett et al., §3.1 and Table 1](https://arxiv.org/abs/2004.11418) | Pass. Ratios 6.8, 569.2222 and 30.5625. The matched paper statistics are 86.8, >99.9 and >99.9. | Original evidence-class rationale is unavailable for those three historical rows. The ratios support no promotion or demotion. |
| Polarization comparability | 626 distinct ledger IDs, including M04363 and M07202/M07222 | Separated Stokes, RR/LL, flux, brightness, fraction, handedness, confidence and limits. Projected the three ILT limits independently and kept signed circular IAU metadata on the applicable ASKAP burst entries. | [de Ruiter et al., pulse polarization methods](https://arxiv.org/abs/2408.11536) · [Anumarlapudi et al., Table B1](https://arxiv.org/abs/2507.13453) | Pass. −58% becomes −0.58 with IAU sign, the 16% linear limit becomes unsigned 0.16, and ILT limits are 0.016, 0.016 and 0.042. | Source text can contain several unresolved measurements or conventions. These stay available as provenance. |
| X-ray units and different V341 Ara components | M07159, M06586, M06580 | Normalized the scaled J1912 value to 1.4×10³⁰ erg s⁻¹. Converted log₁₀ 32.9 to approximately 7.94×10³² erg s⁻¹ for the conditional soft blackbody only. Added the documented 0.3–10 keV bounds to M06580. | [Schwope et al., abstract and Table 1](https://arxiv.org/abs/2306.09732) · [Castro Segura et al., §3.5](https://arxiv.org/abs/2008.07462) | Pass. Scaled values, log transformations and uncertainty endpoints, band and component tested. | The integration convention of the conditional component remains unspecified. |
| X-ray status, ranges and normalization | All 58, including M00772, M02093, M02188, M02358, M04373/M04374, M04492/M04493, M06209/M06210 | Assigned explicit scalar, interval, limit, normalization or unavailable fields. Retained distinct distance-scaled model limits and existing distance-only errors on limits. | [v1.0.4 luminosity evidence](data/v1.0.4/xray_luminosity_input.csv) · [de Ruiter et al., XRT methods](https://arxiv.org/abs/2408.11536) | Pass. 36 scalars, one interval, nine fixed censored values, six distance normalizations and six unavailable status rows. One distance normalization is also censored. | Unspecified band, absorption or confidence stays unknown. No new scaled-band or distance-rescaled product is produced. |
| YZ Cnc distance provenance | M06052, M06053, M06051, M05976 | M06052 is the paper estimate at 300 pc. M06053 is the existing RAWDOG calculation from model flux M06051 using the adopted distance M05976 at 233.490631 pc. Corrected the preview distance label. | [Hakala et al., Table 2 and luminosity discussion](https://arxiv.org/abs/astro-ph/0403178) · [Frozen ledger](data/v1.0.4/rawdog_measurements.csv) | Pass. Values remain 1.4×10³² and 7.89×10³¹ erg s⁻¹ with their respective derivation paths. | The paper model’s bolometric absorption convention remains unspecified. |
| Compiler uncertainty floors | R0058/M06152/M06165, R0074/M06880, R0075/M06866 | Retained original and standardized errors and the compiler value with its attributed policy. Flagged the asterisk on R0074 as no verified numerical increase. | [Ridder et al., Tables 3–4](https://arxiv.org/abs/2303.01438) · [Coppejans et al., Table 3](https://arxiv.org/abs/1608.06295) · [Russell et al., Table 1](https://arxiv.org/abs/1605.07136) | Pass. 5.7→5.8, 30→81, and 20→20 µJy checked. The applicable Russell 1% excluded systematic is recorded separately. | Other historical compiler annotations remain provenance until a matching original error is verified. |
| Astrometric frame, epoch and proper motion | All 59 systems, especially U Gem M05818–M05826, GPM M07304/M07305, J1448 M07187/M07188 | Generated typed coordinates using the existing positions, inputs, frame, equinox, reference epoch, motion and procedure. Qualified the published radio alignment. | [Table coordinate methods](docs/TABLE_COORDINATES_FK5_J2000.md) · [Gaia DR3 source data](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I%2F355%2Fgaiadr3) | Pass. Astropy FK5 sky separation <1 μas on all source rows. Reference epochs and provenance cases checked independently. | Exact-byte generator comparison still differs from the retained historical artifact. Some upstream RAJ2000/DEJ2000 response conventions and covariance details were not recoverable. |
| Legacy row reuse and historical withdrawal | R0097, R0098, R0080 | Qualified legacy row 97 by distinct ingestion batches. Retired R0080 explicitly and validated its v1.0.1 source and absence since v1.0.2. | [Withdrawal record](data/v1.0.2/withdrawal_notes.json) · [Identifier registry](data/phase-b-v1/identifier_registry.json) | Pass. Existing IDs, batch-qualified row numbers and historical retirement checked. | Raw row numbers remain meaningful only with source-batch context. |
| AR UMa duplicate nominal setup evidence | M01440/M01442 and M01444/M01446 | Preserved both pairs and qualified their scientific independence. Both pairs match on all ledger fields other than ID. | [Mason et al., §1.3.2](https://doi.org/10.3847/1538-4357/ad27d7) · [Identifier registry](data/phase-b-v1/identifier_registry.json) | Pass. Exact duplicate grouping matches the registry. | Distinct observing epochs could not be established from the published context available for these records. |
| Review-register types | All 323 historical IDs plus 40 development entries | Added issue-nature annotations. Kept history, public status, severity and rationale. Development corrections get distinct PB keys for review. | [Historical register](data/v1.0.4/rawdog_review_issues.csv) · [Annotated review register](data/phase-b-v1/generated/review_register.csv) | Pass. Historical rows reproduced field-for-field and 315 historical open issues remain. | The legacy issue review generally classifies the published status. Scientific closure requires item-specific evidence. |

### Exact field and numerical changes for review

The 24 radio summary IDs whose development projection differs are R0046, R0049, R0050, R0051, R0052, R0054, R0055, R0056, R0057, R0058, R0061, R0062, R0063, R0065, R0066, R0067, R0068, R0069, R0071, R0072, R0073, R0074, R0081 and R0083. For the Hewitt set, the changed preview field shows the nominal center and its accompanying method gives the nominal bandwidth. For the eight Coppejans 2015 cases, their observable units change to per beam and the displayed band uses the explicitly reported 4.226–8.096 GHz setup. The v1.0.4 point-valued fields retained in the archived source CSV and dependencies preserve the old contract.

| Observation | Published start MJD | Independently verified UTC timestamp |
|---|---:|---|
| R0054 | 56984.28431 | 2014-11-23T06:49:24.384Z |
| R0055 | 56985.22726 | 2014-11-24T05:27:15.264Z |
| R0057 | 57029.43229 | 2015-01-07T10:22:29.856Z |
| R0058 | 57028.06830 | 2015-01-06T01:38:21.120Z |

| GPM record | Authors’ frequency center (MHz) | Contributing rows | Fitted maximum (Jy) |
|---|---:|---:|---:|
| R0098 | 154.24 | 5 | 1.561216619447534 |
| R0099 | 200.32 | 179 | 1.77845107732163 |
| R0100 | 812.87890625 | 26 | 0.03300072260663683 |
| R0101 | 1279.40234375 | 17 | 0.016158328711276797 |

The validated X-ray correction or qualification IDs are M00772, M02093, M02188, M02358, M03725, M04373, M04374, M04492, M04493, M06052, M06053, M06209, M06210, M06580, M06586 and M07159. This includes representation-only changes. [Column-level correction register](data/phase-b-v1/generated/correction_register.csv)

## Compatibility, schema and reproducibility

**Schema.** The authoritative inputs are the frozen v1.0.4 ledger and original observation summaries. Targeted additions point to source locations in [radio context](data/phase-b-v1/radio_context.json), [X-ray context](data/phase-b-v1/xray_context.json) and [Barrett Table 1](data/phase-b-v1/barrett_table1.csv). The generated products can be rebuilt with `python scripts/build_phase_b.py`. The [field specification](data/phase-b-v1/schema.json) defines column names, types, primary keys, enumerations and units. The [data dictionary](docs/PHASE_B_DATA_DICTIONARY.md) explains contextual nulls, measurement grain and migration using existing identifiers.

**Compatibility.** Checks compare the released 30-entry checksum manifest, both emission checksums, the exact ZIP SHA-256 and 64-member ZIP CRCs. The unchanged release archive SHA-256 is `2ac295fa97d8efc249e9c63cb47c367986d747eb120a10215d29c7325d9053fb`. The development observation preview uses the same 32 columns and all 100 R IDs. The existing 210-column system summary and frozen input paths continue to be served by the default page. The explicit preview query uses generated development data, reading updated radio observations from a single projection in both table and dialog. Raw source evidence, historical downloads and baseline hash links remain reachable.

| Validation run | Result |
|---|---|
| All 17 Phase B Python tests, including supplied authors’ ECSV | Pass |
| `build_phase_b.py --check`, separate output directory and byte comparison | Pass. Nine outputs and manifest matched the committed development products. |
| `check.py`, `cmd_revision.py --check`, `emission_inputs.py --check`, `reference_links.py --check` | Pass in an isolated worktree. |
| `node scripts/check_presentation.js` | Pass. Historical 59-system table and evidence rendering exercised. |
| Chromium smoke test on development checkout | Pass with default mode and `?phase-b=1`. Verified R0081 main row and dialog, YZ Cnc date and X-ray distance label, and Phase B CSV download. |
| Astrometric scientific equivalence | Pass. Angular tolerance and per-source provenance regression passed. |
| Legacy `table_coordinates.py --check` exact JSON comparison | Existing failure, reproduced on both baseline and development with pinned Astropy 8.0.1. The historical JSON records Astropy 7.2.0 and differs at machine precision. The old artifacts remain frozen. |

Release-archive reconstruction from the exact tag, the legacy website bundle assembly and historical renderer byte reproducibility remain documented in Phase A. The Phase B generator reads and checks frozen positions and does not regenerate historical figures or package a new release.

## Decisions for Phase C review

### Distance inputs

Phase B retains the 50 existing selected system distances and their association with their evidence. The distances below are alternatives and limitations for maintainer review.

| System | Current catalog distance and relevant evidence | Counterpart or model assumptions | Decision to review before a derived luminosity product |
|---|---|---|---|
| GLEAM-X J0704−37 | M04422 geometric 3,010 pc, p16/p84 1,566–6,045 pc. M04418 spectrum/SED 380 ± 10 pc, as used for the CMD and existing X-ray upper-limit inputs. | Gaia posterior is prior-sensitive with negative, low-significance parallax. The SED assumes DA WD and M-dwarf atmospheres, isochrone and dust-map prior. | Compare use-specific sensitivity to the model and weak astrometry. Record the selected ID and distinguish catalog, CMD and X-ray contexts. |
| ILT J1101+5521 | M04294 geometric 504 pc [395, 652]. M04295 photogeometric 710 pc [615, 845]. M04296 SED 333 ± 25 pc, M04297 Gaia-prior fit 337 ± 25 pc, M04298 SED 300 ± 30 pc. | Optical counterpart supports a WD plus low-mass donor interpretation. Geometric versus SED distances depend differently on astrometric and binary-model assumptions. | Select the distance basis for the intended analysis and publish alternatives or a sensitivity range. |
| ASKAP J1745−5051 | Catalog scalar absent. M04669 two-component SED 322 +70/−61 pc. M04668 earlier conservative 400–9,100 pc astrometric/photogeometric range. | Gaia association is recorded, BP/RP is blended and unsuitable for the adopted CMD, and the optical model fixes WD mass and uses a donor-sequence constraint. | Assess the SED model’s applicability to the science case. Preserve the earlier range as separate evidence. |
| ASKAP J1448−6856 | Catalog scalar absent. M07275 and M07283 assume 3,000 pc and 1,000 pc as pre-bounce and period-bouncer examples. M07291 and M07292 give conditional lower limits of 2,700 and 830 pc. | Radio location lacks a secure Gaia counterpart. The conditional limits depend on the assumed donor and infrared bound. | Withhold a single scalar until the counterpart or distance model supports it. If needed, report scenario dependence explicitly. |
| GPM J071507−114153 | Catalog scalar absent. M07324 YMW16 3,600 pc, M07325 NE2001 7,400 pc. No independent distance error is supplied in those records. | Gaia DR3 is position-only. DM estimates depend on Galactic electron-density models and possible binary-environment contribution. | Review updated astrometry and local DM before treating a model value as a distance measurement. |

[Released distance and counterpart evidence](data/v1.0.4/rawdog_measurements.csv) · [CMD distance methods](docs/PLOTTING_METHODS.md)

### Proposed image-peak eligibility

| Evidence available | Phase C proposal |
|---|---|
| Published integrated source flux density in Jy | Use the published integrated quantity and its observing scope when it fits the analysis. |
| Peak Jy beam⁻¹ with explicit unresolved point-source evidence | Consider an explicitly flagged derived flux density only if the source is unresolved in the relevant observation and the restored-beam normalization, fit or recovery, calibration and any smearing or weighting losses justify equality. Preserve the original per-beam peak and the supporting measurement IDs. |
| Peak brightness in a fast snapshot, multi-pulse maximum, or time-averaged continuum image | Verify point-source and image normalization assumptions independently for the relevant dataset. Preserve time resolution, event statistic and scope even if a conversion is justified. Never substitute a continuum peak for an instantaneous pulse peak. |
| Per-beam upper limit | Require a documented point-source sensitivity construction in the same image/analysis and retain the limit, confidence convention and RMS separately. |
| Resolved, blended, ambiguous or unverified image peak | Retain the native brightness. Withhold a derived flux density until an integrated measurement or defensible explicit source model is available. |
| Fluence | Keep the time-integrated quantity. Any conversion to a mean flux density would require an explicitly matching integration window and documented statistic. |

The Coppejans Table 3 statement that detections are consistent with point sources is useful source evidence for a case-by-case review. The paper’s restored-image measurement context and the source morphology determine eligibility. R0081, R0077 and R0078 have different scope and cadence, so evidence applicable to one measurement will not automatically transfer to the others. [Coppejans et al., Table 3 and §3](https://arxiv.org/abs/1506.00003) · [Rose et al., radio methods](https://www.nature.com/articles/s41550-026-02882-x) · [de Ruiter et al., radio methods](https://arxiv.org/abs/2408.11536)

## Development commits

| Commit | Scope |
|---|---|
| `67fcf54` | Versioned source-backed correction inputs |
| `2d4dcd3` | Radio measurement dimensions and evidence references |
| `d12033e` | Frequency, temporal and polarization normalization |
| `a01be20` | X-ray luminosity representation and distance provenance |
| `3321185` | Astrometry, identifiers and review-history classifications |
| `ee76fcd` | Published and compiled errors, censoring and pulse metadata |
| `df56f10` | Reproducible generation and opt-in preview |
| `dc529ba` | Individual LOFAR pulse contexts and source ambiguity |
| `aac64e2` | Versioned schema, dictionary, and scientific validation |
| `da8a58c` | Documented ASKAP J1448 evidence rationale |

The report commit follows the implementation commits. The submitted branch and bundle carry the full scoped history above.

To import the incremental bundle from a RAWDOG clone that contains the audited web r26 base:

```sh
git fetch /path/to/RAWDOG_Phase_B.bundle refs/heads/codex/rawdog-phase-b:refs/heads/codex/rawdog-phase-b
git switch codex/rawdog-phase-b
```

Review the normalized data and the two Phase C decision tables before approving the next phase.

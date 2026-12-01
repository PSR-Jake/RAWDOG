# RAWDOG Phase C implementation report

**Scientific data products and research usability · 1 December 2026**

Phase C implements adopted distances, per-measurement radio luminosities, distance-evaluated X-ray luminosities, and a 43-column core catalog. The development views preserve original measurement IDs, reported quantities, censoring, model assumptions and literature links. They include a conservative radio analysis selection and a separate table for alternative distances.

Branch `codex/rawdog-phase-c` is based on verified Phase B commit `3075bdd5d38f8f511e0cbcb8b20562e77b6bbe20`. The frozen catalog is v1.0.4 at `89c251b`, and the audited website is web r26 at `db9d84e`. The schema and validated implementation are at `1eef6d6b85d6c4dbacc3913592b68fc4f17a5ff9`. This report follows as a separate commit. The delivery README identifies the final branch tip and bundle prerequisites. GitHub transport lacked write authentication, so review uses the incremental Git bundle. [Phase A audit](https://chatgpt.com/library?file_id=libfile_9f85272202088191b3e2abfd3f7dab1b&account_id=personal) · [Phase B report](RAWDOG_Phase_B_Report.md)

## Catalog integrity and product coverage

| Measure and counting grain | Phase B baseline | Phase C result |
|---|---:|---:|
| Member systems / original radio observation IDs | 59 / 100 | 59 / 100 with identical IDs |
| Original ledger rows / excluded-counterpart rows | 7,219 / 74 | 7,219 / 74 unchanged, with 7,145 member rows |
| Bibliographic IDs / review items | 672 / 323 | 672 / 323 unchanged |
| Polarization / coordinate provenance / correction rows | 628 / 175 / 40 | 628 / 175 / 40 unchanged |
| System summary width | 210 columns | Existing 210 columns plus a separate 43-column core and 392 alias links |
| Preferred / withheld distances | 50 / 9 | 51 / 8, with 266 linked evidence rows |
| Normalized radio candidates | 353 | 354 in the Phase C view, adding existing ledger limit M04481 |
| Eligible radio evidence for Lν / νLν | No derived view | 305 / 163 |
| Radio records at a preferred distance | No derived view | 274 across 51 systems |
| Radio records with 1 kpc coefficients only | No derived view | 31 across 7 systems |
| Radio context groups / equivalence groups among eligible rows | No explicit grouping | 168 / 299 |
| Conservative radio representatives | No recommended view | 141 across 55 systems |
| Eligible radio emission categories | No derived view | 80 continuum, 7 pulse, 20 burst, 5 maximum-pulse, 193 unspecified |
| Eligible radio upper / lower limits | No derived view | 29 / 2 |
| Image-brightness assessments | Evidence retained | 49 cases, 33 conversions, 11 withheld, 5 ineligible |
| Alternative-distance radio rows | No derived view | 9, including 8 ILT cases and 1 GLEAM-X limit |
| X-ray standardized / available records / systems with evidence | 58 / 52 / 26 | 58 / 52 / 26 |
| X-ray outcomes at the preferred distance | Individual derived records | 33 rescaled, 3 retained at factor 1, 16 withheld, 6 unavailable |
| X-ray upper-limit records | 10 | 10 in the evidence, 9 evaluated or retained at the preferred distance |
| Additional direct X-ray flux derivations | No separate view | 3 model-specific routes linked to related exposures |
| Incomplete uncertainty information | Published conventions retained | 41 eligible radio records; 27 X-ray evaluations with incomplete or undecomposable errors |
| Programme coverage | Reference links | 13 programmes, linking 227/354 radio representations, 95/100 original summaries, and 56/59 systems |

The 168 radio context groups combine eligible rows by source, primary reference and observing context. The 299 equivalence groups track known reuse of a measurement separately from that broader grouping. The 141 representatives limit each qualified context to one row and omit alternatives, ambiguous epochs, secondary representations, repeated imaging, aggregates and subsamples. A context may still be a semester or a publication-level bucket. The current provenance cannot establish a catalog-wide count of independent physical exposures. The X-ray and polarization counts likewise describe records with shared inputs.

## Adopted and alternative distances

| System | Phase B preferred | Phase C preferred | Evidence and alternatives |
|---|---|---|---|
| GLEAM-X J0704−37 | M04422, 3,010.02051 pc | M04418, 380 ± 10 pc | Spectroscopic/SED model uses the WD and M-dwarf counterpart. The ±10 pc is the reported model uncertainty. The weak astrometric constraint makes the M04422 geometric posterior prior-sensitive; p16–p84 remains ≈1,566–6,045 pc. [Hurley-Walker et al.](https://doi.org/10.3847/2041-8213/ad890e) |
| ILT J1101+5521 | M04294, 503.860168 pc | Same, with p16–p84 394.788361–651.67334 pc | M04295 ≈710 pc photogeometric, M04296 333 ± 25 pc SED, M04297 337 ± 25 pc Gaia-prior fit, and M04298 300 ± 30 pc SED are available. Use M04296 for the separate luminosity view. [de Ruiter et al.](https://doi.org/10.1038/s41550-025-02491-0) |
| ASKAP J1745−5051 | Withheld | M04669, 322 pc (+70/−61) | WD + donor fit with fixed WD mass, modeled donor, fitted reddening, blended photometry and a qualified Gaia association. M04668 retains the broad earlier astrometric constraint. [Knigge et al., v2](https://arxiv.org/abs/2606.28993v2) · [Rose et al.](https://doi.org/10.1038/s41550-026-02882-x) |
| ASKAP J1448−6856 | Withheld | Withheld | 1,000 and 3,000 pc are companion-dependent scenarios. EMU integrated and burst records preserve distinct scopes and use computational coefficients. [Anumarlapudi et al.](https://arxiv.org/abs/2507.13453) |
| GPM J071507−114153 | Withheld | Withheld | M07324 ≈3,600 pc (YMW16) and M07325 ≈7,400 pc (NE2001) remain model-dependent DM alternatives. [Authors’ pulse data](https://zenodo.org/records/21386095) |

The other existing distance selections and all CMD inputs and figures are unchanged. The CMD already used M04418 for GLEAM-X. The distance table records other differences between the CMD and catalog selection. CM Phe, IX Vel, J1912, V1084 Her, V347 Pup and VV Pup account for the other six withheld scalars.

## Image-brightness decisions

| Evidence | Decision | Observational basis and qualification |
|---|---|---|
| Coppejans 2015, R0049/R0050/R0062/R0063/R0065/R0068/R0069 and R0083, and TT Ari M03472/M03480–M03493 | 23 eligible image records | CASA fitting, unresolved sources and beam details in §3, §4 and Tables 2–4. The two V1084 Her 3σ limits preserve the noise basis. R0083 local RMS of 3.8 µJy beam⁻¹ and the 11.4 µJy bound are separate. TT Ari time and subband slices share inputs. [Coppejans et al.](https://doi.org/10.1093/mnras/stv1225) |
| ASKAP J1745 R0081, M04740 | Eligible under the unresolved-source approximation | The authors use the fitted 22.9 ± 2.3 mJy beam⁻¹ RACS-mid peak from the localized source in a spectral luminosity estimate. Phase C preserves 1.365 GHz and the 900 s image integration containing a pulse. [Rose et al., ASKAP Methods and Extended Data Table 1](https://doi.org/10.1038/s41550-026-02882-x) |
| ILT J1101 R0078 family | 8 eligible, 1 disputed withheld | LOFAR restored images support a point-source extraction at the reported 144 MHz reference. Group range 41–256 mJy beam⁻¹, six peaks and separate 431 mJy beam⁻¹ remain distinct. The 1 s peak shares the 8 s L801324 pulse. The R0078:pulse7 scalar within compound evidence M04350 remains withheld because the source table and frozen transcription give 123 versus 13 mJy beam⁻¹. [de Ruiter et al., Fig. 1 and Extended Data Table 1](https://doi.org/10.1038/s41550-025-02491-0) |
| J1912 R0077 | Withheld | The published envelope remains approximate image brightness. The figure and methods lack enough information to support the conversion for this envelope. [Pelisoli et al.](https://doi.org/10.1038/s41550-023-01995-x) |
| GLEAM-X M04481 | Eligible 30 µJy limit | Original 3σ off-pulse continuum sensitivity at the localized position. RMS follows from the threshold. R0079 pulse amplitude remains unavailable. The exact frequency reference for this limit remains unknown. [Hurley-Walker et al., §2.2](https://doi.org/10.3847/2041-8213/ad890e) |

The 11 withheld image records include 10 unverified point-source conventions and the disputed ILT peak. Four image records are polarized intensity and one is noise. Across radio observables, 36 fail total-intensity eligibility and one lacks a usable numerical value. The eligibility report identifies 142 records with Lν but no justified νLν. M07224 and M07227 retain the ASKAP J1448 author date and MJD 60669, which corresponds to 25 December 2024 UTC. The author date gives 2025. The affected standardized calendar dates are null, and the records are omitted from the conservative sample. [Anumarlapudi et al.](https://arxiv.org/abs/2507.13453)

## Numerical regressions

Astropy independently reproduced the spectral-luminosity units. The first five rows use the same input IDs and distances as the Phase A fixtures.

| Radio record | Distance (pc) | Frequency (GHz) | Lν (erg s⁻¹ Hz⁻¹) | νLν (erg s⁻¹) |
|---|---:|---:|---:|---:|
| AR Sco R0076 | 116.517944 | 5.5 | 1.13709 × 10¹⁷ | 6.25399 × 10²⁶ |
| AE Aqr R0041 | 91.3424377 | 8.988 | 5.48759 × 10¹⁶ | 4.93225 × 10²⁶ |
| AR UMa R0018 | 98.6164398 | 8.988 | 5.02682 × 10¹⁵ | 4.51811 × 10²⁵ |
| AM Her R0032 | 87.9253159 | 3.0 nominal | 5.91996 × 10¹⁵ | 1.77599 × 10²⁵ |
| QS Vir R0088 | 50.1018677 | 3.0 nominal | 1.86213 × 10¹⁵ | 5.58640 × 10²⁴ |
| ASKAP J1745 R0081 | 322 | 1.365 | 2.84091 × 10¹⁸ | 3.87785 × 10²⁷ |
| ILT R0078:pulse3, 8 s | 503.860168 / 333 | 0.144 | 7.77626 × 10¹⁹ / 3.39656 × 10¹⁹ | 1.11978 × 10²⁸ / 4.89105 × 10²⁷ |

GLEAM-X M04481 gives Lν < 5.18322 × 10¹⁵ erg s⁻¹ Hz⁻¹ at 380 pc, or < 3.25215 × 10¹⁷ at the historical median. The GPM coefficients are 1.868 × 10²¹, 2.128 × 10²¹, 3.949 × 10¹⁹ and 1.933 × 10¹⁹ erg s⁻¹ Hz⁻¹ at 1 kpc for 5, 179, 26 and 17 sampled pulses, respectively. Physical distance and absolute luminosity remain null. AR Sco R0076 keeps its 5–12 mJy envelope alongside the nominal scalar. No radio record met the explicit joint independent small symmetric statistical-error gate. Flux-only errors and distance-only endpoints retain source conventions.

| X-ray input | Original evaluation | Result (erg s⁻¹) | Derivation |
|---|---|---:|---|
| AE Aqr M03056 | 4.5 × 10³⁰ at 80 pc | 5.86648 × 10³⁰ | Rescale to 91.3424377 pc |
| AE Aqr M03061 | 5.2 × 10³⁰ at 80 pc | 6.77905 × 10³⁰ | Separate entry at the adopted distance |
| YZ Cnc M06052 | ≈1.4 × 10³² bolometric at 300 pc | 8.48056 × 10³¹ | Rescale rounded published luminosity to 233.490631 pc |
| YZ Cnc M06053 | Existing model flux at 233.490631 pc | 7.89 × 10³¹ | Factor 1. The direct model flux avoids the published luminosity rounding and shares the context of M06052. |
| GLEAM-X M04490 | < 2.2 × 10³⁰ at 1,500 pc | < 1.41191 × 10²⁹ | Rescale rounded original evidence to 380 pc |
| GLEAM-X M04492 / M04493 | Existing flux-derived limits at 380 pc | < 1.55497 × 10²⁹ / < 8.63870 × 10²⁸ | Factor 1. M04492 and M04490 share an exposure with different numerical inputs. |
| ASKAP J1745 M04779 / M04778 | Published ≈10³² at 570 pc and separate source flux | 3.19126 × 10³¹ / 3.10144 × 10³¹ | Rescaled luminosity and 0.5–10 keV unabsorbed flux share an exposure. |
| ILT M04373 / M04371 / M04372 | Conditional bounds at 504 pc and 0.3–10 keV flux limits | Rescaled limits 9.99445 × 10²⁹ / 1.59911 × 10³⁰; direct 1.00241 × 10³⁰ / 1.54918 × 10³⁰ | Blackbody and power law remain distinct and share the exposure. |

Primary evidence includes Eracleous et al. Table 2, Hakala et al. Table 2 and discussion, and the ASKAP and LOFAR X-ray Methods. [Eracleous et al.](https://articles.adsabs.harvard.edu/pdf/1991ApJ...382..290E) · [Hakala et al.](https://arxiv.org/abs/astro-ph/0403178) · [Rose et al.](https://doi.org/10.1038/s41550-026-02882-x) · [de Ruiter et al.](https://doi.org/10.1038/s41550-025-02491-0)

Of 16 withheld X-ray evaluations, eight lack a verified original normalization distance, five lack a preferred distance and three have an unresolved or incompatible model normalization, including the V341 Ara blackbody M06586. Six records have no available luminosity evidence. Distance evaluation preserves the band, absorption, state, model and censoring. Published errors that combine flux and distance remain attached to the original values.

## Review-response matrix

| Review and Phase A finding | Affected records | Implemented response | Validation | Remaining limitation |
|---|---|---|---|---|
| Radio luminosities required manual calculations (§§2–3, 6) | R0076, R0041, R0018, R0032, R0088 and full radio layer | Per-measurement luminosity table, frequency metadata and limits | Five audit fixtures and independent units pass | Measurements vary in state, scope, sensitivity and frequency |
| Distance policy was implicit and differed from CMD (§§2, 6) | M04418/M04422, M04294–M04298, M04668/M04669, J1448, GPM | Adopted/evidence views and alternative-distance luminosities | Exact distance inputs and 51/59 coverage verified | Source-dependent model and counterpart systematics |
| Image peaks and pulse statistics need observation-level treatment (§§2, 4, 6) | Coppejans, R0077/R0078/R0081, M04481, GPM | Image evidence, qualified point-source flux, pulse scope | Conversion tests, ECSV maxima and time resolution pass | J1912 envelope and disputed ILT amplitude withheld |
| X-ray display mixed numerical forms and distance roles (§§2–3, 6) | 58 records, including M07159, M06580/M06586, M06052/M06053 | Standardized and rescaled views with distinct flux routes | Numerical cases and no-double-rescaling checks pass | Heterogeneous models and bands, incomplete error decomposition |
| Wide summaries obscured source parameters (§§1–2, 5–6) | 59 members, linked literature and astrometry | 43-column core, aliases, seven research workflows | IDs and relational joins pass | Competing estimates remain in detailed evidence |
| Survey dominance and non-detections obscured common selection (§§2, 6) | Barrett, Hewitt, Coppejans, Ridder, M06021 and M06286 | Programme links, secondary-compilation flags and Stokes-I limits | Survey and censoring checks pass | Incomplete parent lists and sensitivity modeling |
| Reused observations risk double counting (§§2, 6) | Radio projections, alternate distances, AR UMa pairs | Context and equivalence keys, parent links, conservative sample | Selection uniqueness and alternative isolation pass | Broad context keys cannot certify independence |

## Validation and compatibility

| Check | Result |
|---|---|
| Phase B suite including authors’ GPM `toas.ecsv` | 17/17 pass, including four maxima and coordinate equivalence |
| Phase C suite | 12/12 pass, including historical integrity, schema keys, excluded evidence, applicable transformations and negative cases |
| `check.py`, `cmd_revision.py --check`, `emission_inputs.py --check`, `reference_links.py --check` | Pass in isolated worktree |
| `node scripts/check_presentation.js` | Pass for member table, radio links, Gaia IDs, coordinates and evidence |
| `build_phase_b.py --check` and `build_phase_c.py --check` | Pass. Independent rebuild matches all 18 Phase C files byte-for-byte |
| `examples/phase_c_usage.py` | All seven workflows execute against generated CSVs and evidence |
| Frozen releases | 30 release hashes and 2 emission hashes match. ZIP SHA-256 is `2ac295fa97d8efc249e9c63cb47c367986d747eb120a10215d29c7325d9053fb`. Archive contents and CRCs pass |
| Legacy coordinate `table_coordinates.py --check` | Existing exact-byte failure with Astropy 8.0.1 for the Astropy 7.2.0 file. Scientific equivalence separately passes. |

Phase C outputs are additive and generated from the authoritative ledger and Phase B layer. The original data, corrections, status register, public paths and figures are byte-identical to the baseline. [Development schema](data/phase-c-v1/schema.json) · [Field definitions and reproduction commands](docs/PHASE_C_DATA_DICTIONARY.md)

## Branch commits

| Scope | Commit |
|---|---|
| Distance adoption | `70c8c08` |
| Image policy and shared inputs | `cf6f453` |
| Radio luminosities | `74eccb0` |
| X-ray rescaling and direct flux routes | `df34f8c`, `ba1ef2b` |
| Core and aliases | `beecd6b` |
| Survey provenance | `564265e` |
| Generation and time qualifications | `951c9fa`, `598be51` |
| Scientific usage examples | `5e8ab78` |
| Regression, schemas and dictionary | `d5e71cb`, `be838b4`, `1eef6d6` |

## Maintainer review and Phase D requirements

- Publish versioned paths only after review. Preserve existing downloads and give the core, aliases and per-record evidence navigable joins on stable IDs. Retain coordinate frame, equinox and epoch separately.
- Display point-source eligibility, preferred and alternative distances, computational coefficients, censoring, frequency qualifications, energy bands and emission scope beside scientific values. Expose duplicate and programme qualifications with the conservative analysis view.
- Carry the disputed ILT amplitude, unverified J1912 brightness conversion, ASKAP J1448 calendar conflict, ambiguous AR UMa pairs and model-dependent distances as explicit unresolved items. More complete parent samples and sensitivity models would be needed for an intrinsic occurrence rate. An X-ray common-band product would need separate spectral analysis.

Phase C stops at maintainer review. The development branch has not been merged, deployed or released.

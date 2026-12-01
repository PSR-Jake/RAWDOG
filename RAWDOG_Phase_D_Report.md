# RAWDOG Phase D implementation report

**Scientific website integration · 1 December 2026**

Phase D integrates the Phase B and C scientific products into the existing static catalog. System Explorer searches 59 members using the compact scientific view. Radio Explorer offers the conservative 141-record selection, all 354 evaluations and 628 polarization records. X-ray Explorer shows 58 standardized luminosity/status records and three separately identified direct flux routes. The filtered CSVs retain every field of the matching records at source precision.

The development branch is `codex/rawdog-phase-d`, based on verified Phase C commit `b88d1cc571d4dc32ff8c73435bfff96d2b182afe`. Implementation, documentation and the responsive fixes are at `b0780228dfcd6f6e68564312d3152f3bd3c4c2f3`. The report is a separate commit. The delivery README identifies the final branch tip and exact bundle prerequisite. Historical baselines are v1.0.4 (`89c251b`), web r26 (`db9d84e`) and Phase B (`3075bdd`). Git transport lacked GitHub write authentication. [Phase A audit](https://chatgpt.com/library?file_id=libfile_9f85272202088191b3e2abfd3f7dab1b&account_id=personal) · [Phase B report](RAWDOG_Phase_B_Report.md) · [Phase C report](RAWDOG_Phase_C_Report.md)

## Before and after

| Workflow | Historical website / Phase C | Phase D development website |
|---|---|---|
| Find a system | Main table and stored aliases, legacy 210-field export | Compact default, optional coordinates, beat period, magnetic components and Gaia ID, full 43-field CSV. Normalized typographic variants and evidence-backed aliases. |
| Find observations across systems | System-level radio evidence filters and source detail | Per-record radio frequency, observable, state, statistic, publication status, censoring, programme, image and polarization filters. Separate reference matching and band overlap. |
| Inspect radio luminosity | Phase C CSVs | Separate absolute Lν, νLν and 1 kpc coefficient columns, plus alternate-distance results in the linked details. |
| Inspect X-rays | Legacy source summaries and Phase C CSVs | Per-record original and evaluated luminosity, model, energy bounds, absorption and censoring. Direct flux routes have their own view and retain shared exposures. |
| Trace evidence | Stable source dialog and long ledger sections | Scientific source sections, stable record links, exact ledger and distance IDs, published references, and matched review and correction entries. |
| Download a sample | Historical system-row subset | Matching system, radio, polarization, X-ray or direct-route rows with the complete authoritative header and string values. |
| Figures, historical releases and documentation | v1.0.4 sky and CMD, existing archive paths, historical guides | Same files and downloads, with System Explorer filtering and navigation. User guide and versioned downloads distinguish current development and historical contracts. |

The static generator creates 66 files, including a compact system index, four on-demand measurement indices and 59 lazy source files. It reads upstream products and uses the existing stable figure and source token joins. Exports select exact identifiers from the corresponding full CSV. The site has no database or new runtime dependency. It keeps the existing palette, source dialog, figures and legacy table. A local preview starts with `python3 scripts/serve_preview.py --port 8000`. [User guide](docs/USER_GUIDE.md) · [Website documentation and reproduction](docs/PHASE_D_WEBSITE.md)

## Scientific presentation decisions

- **Distances.** GLEAM-X shows 380 pc from M04418, with the 3,010 pc geometric posterior still available. ILT shows the M04294 geometric median 503.860168 pc and p16/p84 endpoints, plus the distinct 333 pc M04296 alternative. ASKAP J1745 shows 322 pc with reported 261–392 pc endpoints, identified as a model-dependent SED despite the Phase C general posterior tag. The fitted posterior’s endpoint probabilities are unspecified. ASKAP J1448 and GPM have no preferred scalar. Their scenario and DM evidence is in the source details, independent of 1 kpc coefficients. The Phase C adoptions and CMD inputs retain their bytes.
- **Aliases.** The Phase C alias table was supplemented in the website index with AR Scorpii under AR Sco’s existing stable source ID. Marsh et al. gives this long form and abbreviation in the opening paragraph. The addition has its own provenance row. [Marsh et al.](https://arxiv.org/abs/1607.08265)
- **Radio.** The full view preserves observation scope, statistic, evidence classification, censoring and qualitative flags. The conservative view reduces documented shared contexts. Its 141 records include 67 unspecified emission categories, 85 unknown publication detection statuses, 19 upper limits, 4 marginal signals, 53 unknown reference frequencies and 10 coefficient-only records. Counts overlap. Each point-source conversion keeps the original per-beam measurement and separate justification. Polarization joins a radio row only through an established input measurement ID.
- **X-rays.** Published, scaled and retained results keep their own distance references, uncertainty and censoring. Direct flux display adds explicit structured absorption from the route itself. M04778 is unabsorbed per Imbrogno et al. Table C1 and its compatible ledger flux record. M04371 and M04372 are unabsorbed per de Ruiter et al., Swift XRT Methods. The published and direct routes retain linked context IDs. No new luminosity or common-band correction was calculated.
- **Uncertainties and limits.** The details keep original symmetric/asymmetric offsets, distance endpoints and method. Joint uncertainty remains incomplete where documented. Upper and lower limits are displayed as bounds. Unavailable results and withheld conversions have distinct statuses and reasons.

## Rendered browser acceptance

Tested in Chrome against an isolated development preview. Desktop viewport was 1363 × 936 CSS px. The narrow test used a 390 × 844 same-origin iframe, with 375 px of usable page width after its scrollbar. Screenshots in the delivery ZIP come from these rendered views.

| Test | Exact result |
|---|---|
| A. System search | AR Sco canonical name, AR Scorpii, Gaia `6050296829033196032` and that full stable source ID returned AR Sco. Unicode-minus ASKAP aliases matched. System link opened source evidence. |
| B. Distance | Browser returned 380 pc, 503.86 pc and 322 pc for GLEAM-X, ILT and ASKAP J1745 respectively. Both uncertain-distance systems showed unavailable. Verified ASKAP SED label and M04669 ledger navigation. Opened all five alternative-distance disclosures and verified the historical geometric, SED, model and DM records. |
| C. Radio comparison | Conservative continuum, flux-density observable, reference frequency 1–10 GHz gave 41 rows. A 1.45–1.46 GHz reference query excludes R0081, while band overlap includes it under explicitly derived nominal endpoints. Unknown-reference selection includes M04481. |
| D. Limits and coefficients | M06021 showed a censored bound. All four GPM maxima showed blank absolute values with 1 kpc coefficients. ASKAP J1448 likewise left absolute entries blank. Polarization had 628 rows. |
| E. Conservative selection | 141 of 354 before additional filters. Interface displayed the six overlapping qualifications and exposed all 354 on request. |
| F. X-ray science | AE Aqr M03056/M03061 reproduced ≈5.866 and 6.779 × 10³⁰ erg s⁻¹. YZ Cnc M06052 and M06053 appeared separately. GLEAM-X M04490 kept original and evaluated upper bounds, M04492/M04493 showed retained evaluations. ASKAP J1745 showed M04779 and direct M04778, 0.5–10 keV, unabsorbed. |
| G. Provenance | R0081 showed 1.365 GHz, image units, links to historical observation R0081, ledger M04740, preferred distance M04669 and Rose et al. The direct flux M04778 record link reopened after reload and identified shared exposure M04779. |
| H. Filtered export | Downloaded files matched upstream rows and headers field-for-field. System, radio, X-ray and direct exports had 1 × 43, 41 × 110, 3 × 103 and 1 × 28 rows × columns, respectively. |
| I. Figures and historical routes | AR Scorpii filtering left one system in each plot and three point links across two sky panels and CMD. Both plots opened AR Sco. The historical archive download matched v1.0.4 SHA-256. Legacy and Phase B table routes still gave 59 systems. |
| J. Responsive usability | Desktop and narrow explorer rendered, with scrolling contained in the wide table. At narrow width R0088 opened and closed by keyboard and the download control was visible and enabled. The narrow iframe download event did not return a completed file to the test runner; file contents were verified with desktop downloads. |

The export comparisons used independent Python CSV decoding and predicates over the authoritative inputs. The YZ Cnc export contains M06052, M06053 and the separate status record M06054. The direct route export contains XFLUX:M04778. The radio comparison kept its matching limits because no censoring filter was applied. All quoted strings, values, precision, bounds and identifiers matched. The desktop browser filenames describe the selected scientific grain.

## Integrity and reproducibility

| Check | Result |
|---|---|
| Phase B and C regression suites | 17/17 and 12/12 pass, including author pulse data and scientific coordinate equivalence. |
| Phase D targeted tests | Five Python tests pass. Node checks pass for reference and band behavior, empty results and exact CSV serialization, precision and selected order. |
| Phase B, C and D data checks | All pass. An isolated build reproduces all 66 website files exactly. |
| Legacy scientific and presentation checks | `check.py`, `cmd_revision.py --check`, `emission_inputs.py --check`, `reference_links.py --check`, `node scripts/check_presentation.js`, and seven Phase C examples pass. |
| Frozen release and membership | 59 systems, 100 legacy radio IDs, 7,219 ledger IDs including 74 excluded-counterpart rows, 672 references. The v1.0.4 release and all historical figures, coordinate products and Phase B–C CSVs retained their bytes. |
| Phase C scientific counts | 51 preferred distances, 354 radio evaluations, 305 eligible Lν, 274 absolute and 31 coefficient-only, 163 νLν, 141 conservative rows. All 58 X-ray records, 33 rescaled and 3 retained. 43 core fields, 628 polarization and 175 astrometry records. |
| Historical exact-byte coordinate check | Known difference when Astropy 8.0.1 regenerates the Astropy 7.2.0 JSON. The Phase B coordinate-equivalence test still passes. |

## Review-response matrix

| Independent review and audit finding | Phase D response | Evidence / verification | Remaining qualification |
|---|---|---|---|
| Alias and sign variants failed; wide view hid physical properties (A §§4–6, C core) | Stable catalog search, compact core and optional columns | A, B, H | Aliases reflect documented names and variants |
| Observation grain and flux meanings were difficult to filter (A §§2, 5–6, B normalization) | Radio observable, scope, statistic, censoring and programme filters; exact CSV | C–E, H | Heterogeneous conditions and reported quantities |
| Luminosity or distance inputs were disconnected (A §§2–3, C adoption) | Preferred and alternative distance details, absolute and normalized luminosity columns | B, D, G | SED/DM/counterpart and interval qualifications |
| X-ray values, bands and derivations were ambiguous (A §§2–3, B/C X-ray) | Original, standardized, evaluated and direct routes with linked exposures | F, H | No common band or independent-count assumption |
| Evidence and uncertainty were hard to reach (A §§4–6, B review register) | Stable source and record links, ledger jumps, grouped issues and implemented corrections | G, I | Some source access and interpretation remain unresolved |
| Download contracts and methods were fragmented (A §§2, 5–6, C dictionary) | Grouped product links, current guide and preserved historical downloads | H, I, J | Development artifacts await release review |

## Open limitations and Phase E handoff

The ILT disputed pulse, unverified J1912 conversion, ASKAP J1448 calendar/MJD conflict and AR UMa paired setup entries remain qualified. Model-dependent distances, missing frequency metadata, unknown joint uncertainties and incomplete survey parent samples remain visible. The 315 historical open issues span scientific interpretation, judgment, source access, additional data and known limitations. No issues were resolved or reclassified here. The website provides tools for qualified subsets. It cannot establish a statistically complete sample or an intrinsic occurrence fraction.

No population figures, catalog expansion, band conversion or release metadata were introduced. Phase E review should address historical renderer reproducibility, the archived source and Gaia background-query gaps documented in Phase A, cross-browser verification for formal release, final provenance and packaging, and maintainer decisions on licensing, authorship, DOI and publication.

| Development scope | Commit |
|---|---|
| Generated projections and per-source detail | `d432391` |
| Alias evidence and distance-method qualification | `ee26a2e` |
| Explorers, scientific evidence, exports and preview server | `9369668` |
| Guides, generation, export and regression checks | `b06eb6d` |
| Responsive detail and stylesheet revision | `e43dbf1`, `b078022` |

Phase D is ready for maintainer review. The branch has not been merged, the production site has not been deployed and Phase E has not started.

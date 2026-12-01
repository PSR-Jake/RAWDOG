# RAWDOG Phase E acceptance report

**Unpublished v1.1.0-rc1 · website web r27-rc1 · 1 December 2026**

The candidate integrates the Phase B normalized evidence, Phase C derived scientific views and the three Phase D Explorers. Phase E verified the scientific products independently, resolved the responsive download verification gap, clarified scientific presentation and built a deterministic data archive. The historical evidence snapshot and archived release remain v1.0.4.

The development branch is **`codex/rawdog-phase-e`**, based on Phase D **`970bcecdbafef0a3d08ae902fdbac2ceab4c866e`**. The tested implementation and review metadata are at **`b34757aff11194886fba874b4f6bf8957a0b3a47`**. The report is a separate commit. The delivery README and release manifest identify the final branch tip and exact archive source commit. GitHub write authentication was unavailable, so the handoff uses the incremental bundle and a cumulative web r26-based bundle. [Phase A audit](https://chatgpt.com/library?file_id=libfile_9f85272202088191b3e2abfd3f7dab1b&account_id=personal) · [Phase B report](RAWDOG_Phase_B_Report.md) · [Phase C report](RAWDOG_Phase_C_Report.md) · [Phase D report](RAWDOG_Phase_D_Report.md)

## Changes since Phase D

| Topic | Candidate behavior |
|---|---|
| Version clarity | Page, source dialog, CSV filenames and downloads distinguish v1.1.0-rc1, web r27-rc1, scientific schemas 1.0.0 and historical evidence v1.0.4. Explicit v1.0.4 and Phase B modes retain separate labels. |
| Radio layout | Wider selection controls, paired minimum and maximum frequency, fixed compact table columns and wrapped headers with separate units. Scientific notation stays together. Advanced filters retain their previous semantics. |
| Scientific labels | Publication status, reported significance and definition, RAWDOG classification, derived flux-to-uncertainty ratio and luminosity eligibility have separate display fields. X-ray route metadata uses physical unit exponents and names for distance-only and flux-only uncertainties. Raw keys remain in the dictionaries and products. |
| Conservative selection | Concise visible description and a disclosure with all six original qualification counts. It describes documented context reduction. |
| Documentation | Current entry point, method and schema links, migration guide, draft release notes and citation metadata, and a separately reviewable publication decision document. |
| Release tooling | Read-only independent validator, browser acceptance runner, deterministic committed-tree build, archive checksums, environment and source manifests. |

## Scientific inventory

All requested counts were confirmed directly in the source tables and candidate views. The only additive radio entry outside the 353 Phase B rows is the Phase C ledger-derived limit M04481.

| Product or grain | Count | Product or grain | Count |
|---|---:|---|---:|
| Member systems | 59 | Preferred distances | 51 |
| Original R observation IDs | 100 | Original M evidence IDs | 7,219 |
| Excluded-counterpart evidence | 74 | Bibliographic IDs | 672 |
| Phase B normalized radio | 353 | Phase C radio evaluation | 354 |
| Eligible spectral luminosity rows | 305 | Absolute spectral luminosity rows | 274 |
| 1 kpc coefficient-only rows | 31 | Eligible reference-frequency-scaled rows | 163 |
| Conservative representatives | 141 | Polarization records | 628 |
| Coordinate provenance rows | 175 | Standardized X-ray luminosity/status rows | 58 |
| X-ray distance rescalings | 33 | Existing X-ray evaluations retained | 3 |
| Separate direct flux routes | 3 | Core catalog fields | 43 |
| Historical review items | 323 | Source-backed correction entries | 40 |

The 315 open historical review items span interpretation, judgment, access, additional-data or reanalysis requests, and scientific limitations. The 74 excluded records remain in the evidence archive with audit provenance and outside member products.

## Independent science acceptance

The candidate validator reads CSVs directly, without importing the generators. Its independent Decimal calculations use 4πd²F and the relevant GHz conversion, calculate the distance-square factors for X-rays, and verify bounds and eligible uncertainty terms. In total it checked 321 spectral, 177 frequency-scaled, 540 distance-only endpoint and 490 flux-only uncertainty fields, including alternate-product values. It verified 38 evaluated X-ray fields and all three direct flux routes. These are populated fields rather than independent exposures.

| Case | Independent result and qualification |
|---|---|
| Preferred distances | M04418 GLEAM-X 380 pc, M04294 ILT 503.860168 pc and M04669 ASKAP J1745 322 pc. J1448 and GPM remain without a scalar. The candidate carries eight ILT alternate-distance products for M04296 and one GLEAM-X product for M04422, isolated from the default selection. |
| ASKAP J1745 R0081 | 22,900 µJy beam⁻¹ image peak, source-backed point-source interpretation and 1.365 GHz reference. At 322 pc Lν is 2.84091 × 10¹⁸ erg s⁻¹ Hz⁻¹ and νLν is 3.87785 × 10²⁷ erg s⁻¹. Nominal frequency endpoints remain separate. |
| GPM and ASKAP J1448 | R0098 yields the coefficient 1.86799 × 10²¹ erg s⁻¹ Hz⁻¹ at 1 kpc and has null absolute luminosity. All four GPM maxima stay event statistics, and J1448 also uses coefficients. |
| Withheld brightness and limits | J1912 R0077 and ILT R0078:pulse7 remain withheld. All ineligible rows lack computed luminosity. Censored records retain limit fields. |
| AE Aqr and YZ Cnc | M03056/M03061 evaluate to 5.86648 × 10³⁰ and 6.77905 × 10³⁰ erg s⁻¹. YZ Cnc M06052 evaluates to 8.48056 × 10³¹ erg s⁻¹. M06053 retains 7.89 × 10³¹ erg s⁻¹ and its shared context. |
| GLEAM-X and V341 Ara | M04492 and M04493 keep factor 1 at 380 pc. M04490 evaluates as a conditional bound. V341 Ara M06580 is 0.3–10 keV and M06586 converts the original log representation to 7.94328 × 10³² erg s⁻¹. J1912 M07159 verifies 1.4 × 10³⁰ erg s⁻¹. |
| Direct flux | M04778 yields 3.10144 × 10³¹ erg s⁻¹ in 0.5–10 keV. M04371/M04372 yield limits of 1.00241 × 10³⁰ and 1.54918 × 10³⁰ erg s⁻¹ in 0.3–10 keV. All three use flux-specific unabsorbed provenance and preserve the related exposure identity. |
| Coordinates and IDs | 59 sky, 59 table and 57 released epoch-2000 rows. U Gem retains J2000.0, GPM retains J2016.0, and ASKAP J1448 uses assumed alignment and no known epoch. Current positions match the retained table numerically. |

The original 34 Phase B, C and D regression tests passed, including the GPM author ECSV and astronomical coordinate-equivalence check. Phase A and later reports preserve source-backed correction and original review context. The Phase E calculations and browser results above are newly executed acceptance checks.

## Browser and actual download acceptance

| Engine | Desktop 1365 × 950 CSS px | Narrow top-level 390 × 844 CSS px |
|---|---|---|
| Chromium 158.0.8127.0 | Passed. The 1,256 px radio table fits its 1,256 px container and all headers fit. | Passed. Contained table scroll and Enter/Escape verified. R0088 CSV completed and matched all 110 fields. |
| Firefox 153.0 | Passed. The 1,256 px radio table fits its container and all headers fit. | Passed. Contained table scroll and Enter/Escape verified. R0088 CSV completed and matched all 110 fields. |
| WebKit 26.5 | Installed executable could not launch because the host lacks GTK 4, Graphene, HarfBuzz ICU, libmanette, libhyphen and GLESv2. | Unexecuted. Safari and physical mobile devices were unavailable. |

Both tested engines passed search by canonical name, documented alias, Unicode minus, Gaia and stable identifier. Every special-source alternative-distance disclosure was opened. Radio tests exercised continuum, individual pulse, maximum pulse and burst, unknown/reference/overlapping frequency, publication status and limit selection, separate absolute and coefficient columns, and the conservative selection. X-ray tests verified input/evaluated values, censoring, separate direct flux and shared context. Source and measurement permalinks reopened after reload. Observational and ledger IDs, literature links, figure source navigation and both historical modes were exercised.

| Download fixture | Expected and observed in each engine |
|---|---|
| System, ASKAP J1745 | 1 row × 43 fields. Exact source and Gaia identifiers. |
| Radio, conservative 1–10 GHz continuum flux density | 41 rows × 110 fields. Same IDs after switching views and returning. Reset restores 141 rows. |
| Polarization, ASKAP J1448 | 38 rows × 59 fields, preserving original unit, statistic and limits. |
| X-ray, YZ Cnc | 3 rows × 103 fields, M06052, M06053 and M06054. |
| Direct X-ray, ASKAP J1745 | 1 row × 28 fields, XFLUX:M04778 and structured unabsorbed provenance. |
| Empty system result | 0 data rows. Full 43-field header and correct reset behavior. |
| Narrow radio, QS Vir R0088 | Completed file, 1 row × 110 fields; no iframe. |
| Historical v1.0.4 download | Exact SHA-256 `2ac295fa97d8efc249e9c63cb47c367986d747eb120a10215d29c7325d9053fb`. |

Python independently computed the selections from authoritative CSVs, compared exact values including nulls, censoring, units, precision and provenance, and matched file order to the rendered keys. Separate Node tests verify escaped quotes and multiline fields. The review package contains the browser JSON, actual filtered files and screenshots.

## Historical compatibility, build and documentation

- Frozen directories, Phase B and C scientific tables, Phase D generated projections, historical figures, source assets and archive compare byte-identically with the verified Phase D base. The frozen release manifest verified.
- The independent science check, Phase B–D suites, historical scientific check, CMD, emission and reference checks, both Node presentation/CSV checks and seven usage examples passed in an isolated checkout. The only legacy exact-file failure remains historical FK5 JSON regeneration. Scientific equivalence passes.
- Both candidate builds staged the exact candidate commit in separate directories, regenerated 9 Phase B, 18 Phase C and 66 website outputs, and confirmed their bytes against tracked inputs. The resulting archive builds match byte-for-byte in the recorded environment. The manifest records SHA-256 for input and generated files, ship list, website source hashes, source commit and build commands. ZIP member integrity and its internal and external SHA-256 files were checked. Python 3.12.14, Astropy 8.0.1, Matplotlib 3.11.2, NumPy 2.5.3, pandas 3.1.2, Node 24.22.3 and zlib 1.3.2 were recorded.
- Documentation relative paths and the current version, methods and keys were checked in the full checkout. The original historical packager remains separate. Historical inputs that cannot be reconstructed include some ingestion masters and the original Gaia background query. The retained density grid and legacy source/figure assets are sufficient for these candidate products. The Phase A renderer difference and earlier index/bundle reproduction gaps remain documented. No historical figures were regenerated.
- The legacy coordinate artifact records Astropy 7.2.0. Its exact-file regeneration differs under pinned 8.0.1. This candidate preserves the artefact rather than treating floating-point formatting differences as a new coordinate revision.

[Candidate docs and reproduction](docs/RELEASE_CANDIDATE.md) · [Migration](docs/MIGRATION_1.1.0.md) · [Draft release notes](docs/RELEASE_NOTES_1.1.0_DRAFT.md) · [Publication decision document](docs/MAINTAINER_RELEASE_DECISIONS.md)

## Review-response matrix

This matrix covers the substantive findings transcribed in Phase A §§2 and 5 and the available original review summary. The full original independent review text could not be recovered separately. Statuses below distinguish implemented behavior from unresolved scientific or publication questions.

| Original finding or Phase A confirmation | Candidate response and verification | Disposition |
|---|---|---|
| GPM maxima appeared like continuum flux | R0098–R0101 typed as max sampled pulse, event count and input provenance. Original ECSV rechecked. | Resolved |
| ILT and J1912 per-beam data could be read as point-source flux | Typed brightness; R0078 pulse time resolution and source-backed eligibility. The disputed seventh pulse and J1912 remain withheld. | Resolved with qualification |
| ASKAP J1745 quantity and band discrepant | R0081 fixed to image peak, 1.365 GHz and qualified 288 MHz bandwidth. Verified M04740 and luminosity. | Resolved |
| V603 Aql point/peak ambiguity and ASKAP J1448 mixed states | Retained peak units and point-source assessment, distinct EMU integrated and burst views, preserved MJD conflict. | Resolved with qualification |
| V388 Peg, AE Aqr and AR UMa detection labels confusing | Separated publication status, significance, RAWDOG classification and flux ratio. Legacy labels retained with rationale status. | Resolved with qualification |
| MeerKAT tuning described as coverage | Retained nominal types and evidence. Browser distinguishes R0081 reference from nominal overlap; Hewitt and follow-up configurations preserved. | Resolved |
| Polarization and limits buried in free text | 628 typed polarization rows, distinct kinds and bounds. Browser filtered polarization exports exactly. | Resolved |
| Reported precision, averages, flux origins and compiled errors mixed | Historical values retained. Candidate carries reported precision, statistic and source/compiled provenance; exports preserve original precision. | Resolved |
| Derived radio calculations hard to reproduce | Per-record Lν and νLν, qualifiers and shared inputs. Independently checked all populated eligible fields and alternates. | Resolved |
| Distance assumptions buried and discrepant with CMD | Explicit 51-source adoption; GLEAM-X/ILT/J1745 alternatives accessible; J1448 and GPM remain model-based. CMD selection remains independently documented. | Resolved with qualification |
| J1912 and V341 Ara X-ray representations inconsistent | Scaled and log quantities normalized, original model dependence retained. Both representative transforms rechecked. | Resolved |
| X-ray bands, absorption and unavailable versus limits ambiguous | Typed quantities preserve original bands, models, unknowns and limits. Flux-specific absorption visible in direct view. | Resolved with qualification |
| X-ray distance rescaling incomplete or relabeled | Preserved separate flux/rounded-luminosity routes. AE Aqr, YZ Cnc and retained GLEAM-X limits checked. | Resolved |
| SU UMa and SS Cyg compilation floor interpretation | Phase B separates published and compiled errors and tested numeric discrepancies. | Resolved |
| Dates and confidence metadata inconsistent | YZ Cnc and SU UMa MJD comparisons fixed. ASKAP J1448 conflict and unknown confidence stay explicit. | Resolved with qualification |
| Wide summary, long ID lists, ambiguous missing values and internal terms | Compact 43-field core, scientific detail labels, explicit null and eligibility states, ledger links on demand. | Resolved |
| Astrometry and figure selections hard to interpret | Frame/epoch and provenance per product. Original map and CMD remain interactive, with historic inputs preserved. | Resolved with qualification |
| Survey coverage, non-detections and representativeness | Programme provenance and ledger-only Stokes-I limits available. Incomplete parent samples restrict rate inference. | Known limitation |
| Duplicate row 97 and retired R0080 | R0097 and R0098 use stable IDs. R0080 remains recorded as withdrawn. | Resolved |
| AR UMa duplicate independence uncertain | Explicit relationship qualifications preserve both paired records. | Deferred for scientific reasons |
| Headline review count implied uniformly confirmed defects | Original 323 records preserved, 315 historic open classified by issue nature; 40 correction entries remain traceable. | Resolved |
| Aliases, evidence links and multiple observations inefficient | Alias and Unicode searches, compact record rows, keyed evidence jumps and stable links tested. | Resolved |
| Blank or disconnected interactive figures | In both engines System filters update the sky map and CMD, and plot markers open the source. | Resolved |
| Downloads selected systems instead of precise measurement subsets | All five relevant types support exact filtered exports, and a narrow top-level download completes. | Resolved |
| Documentation, citation and archival readiness | Current guide, schema and decisions, draft citation and release notes. Public version, rights, creators and DOI still await approval. | Awaiting maintainer decision |
| Historic rebuild and archive consistency | New candidate build determinism checked separately. Some old inputs/renderer settings remain unavailable. | Resolved with qualification |

## Release-readiness checklist

| Approval | Status before public action |
|---|---|
| Scientific data | Pending maintainer approval of validated inventory and qualifiers |
| Website | Pending review of the candidate and unexecuted WebKit/Safari coverage |
| Archive | Pending review of manifest, checksums and scope |
| Version | Proposed v1.1.0, pending confirmation |
| License | Pending rights and attribution decisions |
| Authorship | Pending approved creators, order and contributor details |
| Citation | Pending vetted metadata and identifiers |
| DOI | Pending archive and persistent identifier authorization |
| GitHub publication | Pending explicit merge, tag and release authorization |
| Production deployment | Pending explicit authorization and production verification |

The proposed later workflow is to approve the release contents and rights first, then finalize metadata and checksum the approved version. The version-specific archive DOI would identify the exact scientific data release. A concept DOI identifies the dataset family, while a GitHub software release identifies a code version. Archival registration, publication and deployment remain separate decisions. The candidate is ready for maintainer inspection under these limits.

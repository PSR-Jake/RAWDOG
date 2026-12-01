# RAWDOG v1.1.0 release candidate

The unpublished candidate is **v1.1.0-rc1**, with website revision **web r27-rc1** and the original evidence from **v1.0.4**. The Phase B normalization, Phase C products and Phase D web projections each use schema 1.0.0. The candidate provides additive views over the frozen evidence.

| Start here | Applicable guidance |
|---|---|
| Catalog overview and search | [Overview](../README.md) · [Current Explorer](../index.html) · [Scientific user and download guide](USER_GUIDE.md) |
| Radio units, observation type and uncertainty | [Normalized measurements and limits](PHASE_B_DATA_DICTIONARY.md) · [Radio luminosity methods](PHASE_C_DATA_DICTIONARY.md#radio-luminosities) |
| Distance and independent records | [Distance policy](PHASE_C_DATA_DICTIONARY.md#distances-and-the-core-table) · [Shared inputs and selection](PHASE_C_DATA_DICTIONARY.md#shared-inputs-and-research-selection) |
| X-ray bounds, models and absorption | [X-ray methods](PHASE_C_DATA_DICTIONARY.md#x-ray-products) · [Direct-flux route fields](PHASE_D_WEBSITE.md#data-flow-and-contracts) |
| Astrometry and survey provenance | [Coordinate provenance](TABLE_COORDINATES_FK5_J2000.md) · [Survey limitations](USER_GUIDE.md#known-limitations) · [Historical plot inputs](PLOTTING_METHODS.md) |
| Compatibility and changes | [Migration guide](MIGRATION_1.1.0.md) · [Draft release notes and changelog](RELEASE_NOTES_1.1.0_DRAFT.md) · [Historical release notes](RELEASE_NOTES.md) |
| Validation and attribution | [Acceptance report](../RAWDOG_Phase_E_Report.md) · [Review and publication decisions](MAINTAINER_RELEASE_DECISIONS.md) · [Draft citation](../release/1.1.0-rc1/CITATION.cff) |

## Data package contents

The candidate ZIP preserves the checkout-relative product paths and original CSV headers. A blank field is null unless its historical field definition says otherwise. Keep all catalogue and Gaia identifiers as strings. Full field definitions, physical units, eligibility, and provenance conventions are in the [Phase B](PHASE_B_DATA_DICTIONARY.md) and [Phase C](PHASE_C_DATA_DICTIONARY.md) dictionaries and [1.0.0 B](../data/phase-b-v1/schema.json) and [1.0.0 C schemas](../data/phase-c-v1/schema.json). The packaged browser projections are for inspection and reproduction. Use the verified Git checkout to preview the website with its historical download paths.

| Product paths relative to the checkout | Row grain and linkage | Quantity or eligibility |
|---|---|---|
| `data/v1.0.4/rawdog_source_summary.csv`, `rawdog_radio_observations.csv`, `rawdog_measurements.csv`, `rawdog_references.csv` | Historical 210-field system summary, stable R observation IDs, M ledger IDs, reference key and ID | Released values, original evidence, excluded counterpart audit. Historical numeric values and provenance remain unchanged. |
| `data/phase-b-v1/generated/radio_observations_preview.csv`, `radio_measurements.csv` | R summaries and normalized `record_id`, respectively. Source and evidence IDs link both views. | Typed quantity, statistic, scope, time, bounds, units, uncertainty and publication status. Use normalized values for candidate analyses. |
| `data/phase-b-v1/generated/polarization_measurements.csv`, `coordinates.csv` | `record_id` and original M IDs. Coordinates keyed by source and product. | Fractions, flux density, image brightness or bounds with their own conventions. Coordinates in degrees, with frame, equinox and epoch. |
| `data/phase-c-v1/generated/rawdog_systems_core.csv`, `source_aliases.csv`, `adopted_distances.csv`, `distance_evidence.csv` | Core and preferred distance by source ID, aliases by source and name, evidence by distance M ID | Catalog properties and pc distances with method, uncertainty type and rationale. Unknown distance stays null. |
| `data/phase-c-v1/generated/radio_luminosities.csv`, `radio_alternative_distances.csv`, `radio_analysis_sample.csv` | Radio `product_id`, underlying radio ID and source ID. Alternatives join `default_product_id`. | Lν in erg s⁻¹ Hz⁻¹ and νLν in erg s⁻¹. Separate coefficients at 1 kpc. Uses eligible flux, approved distance and a justified reference frequency where needed. Bounds and intervals retained. |
| `data/phase-c-v1/generated/radio_image_brightness.csv`, `radio_measurement_relationships.csv`, `radio_survey_provenance.csv`, `observing_programs.csv` | Radio record or programme IDs. Observation context, parent and equivalence keys are provenance. | Original image units and point-source assessment, shared inputs and programme selection. Context groups may contain shared measurements. |
| `data/phase-b-v1/generated/xray_measurements.csv`, `data/phase-c-v1/generated/xray_luminosities.csv` | M ID, source, underlying distance and input M IDs | Original representation and typed erg s⁻¹ intervals or bounds, plus supported distance evaluation. B and C standardized files are identical for compatibility. |
| `data/phase-c-v1/generated/xray_direct_flux_routes.csv`, `assets/phase-d-v1/xray_direct_flux_view.csv` | Derived product ID, flux M ID, related luminosity M ID and observing context ID | Input flux in erg cm⁻² s⁻¹, output erg s⁻¹. The Phase D projection adds flux-specific absorption convention and evidence. |
| `data/phase-b-v1/generated/review_register.csv`, `correction_register.csv`, `data/phase-c-v1/generated/eligibility_report.csv` | Issue ID, correction entries referencing record IDs, or product-linked withholding record | Complete historical issue history, correction rationale and blocked derivations. 315 historical open items include several scientific and access categories. |

The archive includes the original ledger and comprehensive summary once. Separate normalized, adopted and derived representations remain at their versioned paths. The frozen v1.0.4 ZIP, older archives and earlier renderer outputs are preserved in Git and the historical website downloads.

## Build and verify

Use the exact reviewed commit recorded in the delivery README. Work from the Git checkout in an isolated environment with Python 3.12 or later. The example script uses pandas and the Phase B regression suite also uses the authors’ supplementary ECSV.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt pandas
python scripts/validate_release_candidate.py
python scripts/build_release_candidate.py --commit HEAD --output /tmp/rawdog-rc1-a
python scripts/build_release_candidate.py --commit HEAD --output /tmp/rawdog-rc1-b
cmp /tmp/rawdog-rc1-a/RAWDOG-v1.1.0-rc1.zip /tmp/rawdog-rc1-b/RAWDOG-v1.1.0-rc1.zip
(cd /tmp/rawdog-rc1-a && sha256sum -c ARCHIVE_SHA256.txt)
```

The packager stages an exact Git tree. It regenerates the three scientific and website layers in order and compares their bytes with the committed products. It runs the independent validator and emits `release-manifest.json`, `SHA256SUMS.txt`, `ARCHIVE_SHA256.txt` and `scientific-validation.json`. The manifest captures source commit, versions, inputs, output checksums, environment, build commands and the committed browser record. Sorted paths, a consistent Git-derived UTC timestamp, permissions and compression make the two archives identical in the recorded environment. After extraction, verify the complete payload from the archive root using `sha256sum -c release/1.1.0-rc1/SHA256SUMS.txt`. The sidecar archive checksum applies to the ZIP itself.

```sh
python scripts/test_phase_b.py --gpm-ecsv /path/to/toas.ecsv
python scripts/test_phase_c.py
python scripts/test_phase_d.py
node scripts/check_presentation.js
node scripts/check_phase_d_web.js
python examples/phase_c_usage.py
```

Acquire `toas.ecsv` from the authors’ release identified in [Phase B’s test and schema documentation](PHASE_B_DATA_DICTIONARY.md). Its hash is checked by the test. The ECSV is a test input and is outside the candidate archive.

## Local preview and browser acceptance

Run `python scripts/serve_preview.py --port 8000` in the imported checkout and open [http://127.0.0.1:8000](http://127.0.0.1:8000). Select the three explorers, figure filters or historical downloads. For the original catalog view use `?catalog=v1.0.4`. For the older normalized preview use `?phase-b=1`. Old source links retain their IDs and fragment format. A candidate permalink also accepts a record fragment.

The optional browser test runner requires Playwright and available browser executables. Install it in a separate test directory and point `RAWDOG_PLAYWRIGHT` at the installed package path. `RAWDOG_BROWSERS` takes a comma-separated list from `chromium,firefox,webkit`. Optional per-engine variables `RAWDOG_CHROMIUM_EXECUTABLE`, `RAWDOG_FIREFOX_EXECUTABLE` and `RAWDOG_WEBKIT_EXECUTABLE` override installed executables. Tests serve the checkout on an ephemeral loopback port.

```sh
node scripts/accept_release_browser.cjs /tmp/rawdog-browser-acceptance
python scripts/validate_release_candidate.py --browser-exports /tmp/rawdog-browser-acceptance
```

The desktop checks exercise the three explorers, historical figures and downloads. The 390 × 844 CSS px test uses a top-level browser page and saves a completed radio CSV. The Python path independently computes selected rows, validates headers and order from rendered keys, and compares every value to the inputs. This is responsive browser testing. A physical mobile device, Safari and any unavailable engine must be recorded separately.

## Historical reconstruction

| Retained inputs and limitation | Implication |
|---|---|
| Frozen v1.0.4 snapshot, tag, ZIP and checksums | Published v1.0.4 archive reproduction belongs at its tag. Current docs would change the older archive recipe's inputs. The candidate never invokes that packager. |
| Legacy pre-publication summary/measurement masters are incomplete | The current public evidence and transformation inputs suffice for present candidate products. The original data ingestion cannot be reconstructed end-to-end. |
| Retained Gaia density grid and CMD input exist. The original query that populated the Gaia cache is unavailable. | The published CMD background and source-specific choices are preserved. The historical query and original parent Gaia cache cannot be independently regenerated from this repository. |
| Frozen FK5 table JSON records Astropy 7.2.0. Current regression dependency is 8.0.1. | Scientific coordinate equivalence passes. The exact historical JSON regeneration differs at floating-point precision. This check runs separately. |
| Frozen sky and CMD figures were rendered under historical settings, with published web r26 PDFs reporting Matplotlib 3.10.8. | No figures are regenerated during candidate packaging. Scientific CMD selections remain unchanged. Current Matplotlib 3.11.2 checks do not imply legacy figure byte equivalence. |
| Legacy deployed index and source JSON are retained. The old generation helper does not recreate all deployed bytes from published CSVs. | The deterministic Phase D candidate projection regenerates independently from the retained inputs. The older site generation gap remains historical. |

[Historical reproduction workflow](REPRODUCING.md) · [Phase A audit](https://chatgpt.com/library?file_id=libfile_9f85272202088191b3e2abfd3f7dab1b&account_id=personal)

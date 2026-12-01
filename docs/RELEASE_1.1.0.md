# RAWDOG v1.1.0 release guide

**Catalog v1.1.0 · website web r27 · historical evidence v1.0.4.** Phase B normalization, Phase C derived products and Phase D website projections retain schema 1.0.0. The final release retains the reviewed values and evidence IDs, with the authorized DR2 interpretation updates.

[Scientific user guide](USER_GUIDE.md) · [Data dictionary and methods](PHASE_C_DATA_DICTIONARY.md) · [Migration](MIGRATION_1.1.0.md) · [Release notes](RELEASE_NOTES_1.1.0.md) · [Licensing and source credits](../LICENSING.md) · [Publication gates](PUBLICATION_READINESS_1.1.0.md)

## Citation

Zhao, J. (2026). RAWDOG: RAdio White Dwarf catalOG (v1.1.0). [https://github.com/PSR-Jake/RAWDOG](https://github.com/PSR-Jake/RAWDOG)

RAWDOG is a literature-based compilation. Please cite RAWDOG and the original scientific publications for the measurements, adopted properties and derived-quantity inputs you use. The catalog citation does not replace those original citations. Citation is scholarly practice and voluntary for original material under CC0. For radio luminosities, follow both the measurement reference keys and the selected distance ID in the [scientific citation guide](USER_GUIDE.md#citation-and-versions). [Machine-readable citation](../CITATION.cff)

## Data package contents

The v1.1.0 ZIP preserves the checkout-relative product paths and original CSV headers. A blank field is null unless its historical field definition says otherwise. Keep all catalogue and Gaia identifiers as strings. Full field definitions, physical units, eligibility, and provenance conventions are in the [Phase B](PHASE_B_DATA_DICTIONARY.md) and [Phase C](PHASE_C_DATA_DICTIONARY.md) dictionaries and [1.0.0 B](../data/phase-b-v1/schema.json) and [1.0.0 C schemas](../data/phase-c-v1/schema.json). The packaged browser projections are for inspection and reproduction. Use the verified Git checkout to preview the website with its historical download paths.

| Product paths relative to the checkout | Row grain and linkage | Quantity or eligibility |
|---|---|---|
| `data/v1.0.4/rawdog_source_summary.csv`, `rawdog_radio_observations.csv`, `rawdog_measurements.csv`, `rawdog_references.csv` | Historical 210-field system summary, stable R observation IDs, M ledger IDs, reference key and ID | Released values, original evidence, excluded counterpart audit. Historical numeric values and provenance remain unchanged. |
| `data/phase-b-v1/generated/radio_observations_preview.csv`, `radio_measurements.csv` | R summaries and normalized `record_id`, respectively. Source and evidence IDs link both views. | Typed quantity, statistic, scope, time, bounds, units, uncertainty and publication status. Use normalized values for v1.1.0 analyses. |
| `data/phase-b-v1/generated/polarization_measurements.csv`, `coordinates.csv` | `record_id` and original M IDs. Coordinates keyed by source and product. | Fractions, flux density, image brightness or bounds with their own conventions. Coordinates in degrees, with frame, equinox and epoch. |
| `data/phase-c-v1/generated/rawdog_systems_core.csv`, `source_aliases.csv`, `adopted_distances.csv`, `distance_evidence.csv` | Core and preferred distance by source ID, aliases by source and name, evidence by distance M ID | Catalog properties and pc distances with method, uncertainty type and rationale. Unknown distance stays null. |
| `data/phase-c-v1/generated/radio_luminosities.csv`, `radio_alternative_distances.csv`, `radio_analysis_sample.csv` | Radio `product_id`, underlying radio ID and source ID. Alternatives join `default_product_id`. | Lν in erg s⁻¹ Hz⁻¹ and νLν in erg s⁻¹. Separate coefficients at 1 kpc. Uses eligible flux, approved distance and a justified reference frequency where needed. Bounds and intervals retained. |
| `data/phase-c-v1/generated/radio_image_brightness.csv`, `radio_measurement_relationships.csv`, `radio_survey_provenance.csv`, `observing_programs.csv` | Radio record or programme IDs. Observation context, parent and equivalence keys are provenance. | Original image units and point-source assessment, shared inputs and programme selection. Context groups may contain shared measurements. |
| `data/phase-b-v1/generated/xray_measurements.csv`, `data/phase-c-v1/generated/xray_luminosities.csv` | M ID, source, underlying distance and input M IDs | Original representation and typed erg s⁻¹ intervals or bounds, plus supported distance evaluation. B and C standardized files are identical for compatibility. |
| `data/phase-c-v1/generated/xray_direct_flux_routes.csv`, `assets/phase-d-v1/xray_direct_flux_view.csv` | Derived product ID, flux M ID, related luminosity M ID and observing context ID | Input flux in erg cm⁻² s⁻¹, output erg s⁻¹. The Phase D projection adds flux-specific absorption convention and evidence. |
| `data/phase-b-v1/generated/review_register.csv`, `correction_register.csv`, `data/phase-c-v1/generated/eligibility_report.csv` | Issue ID, correction entries referencing record IDs, or product-linked withholding record | Complete historical issue history, correction rationale and blocked derivations. 315 historical open items include several scientific and access categories. |

The archive includes the original ledger and comprehensive summary once. Separate normalized, adopted and derived representations remain at their versioned paths. The frozen v1.0.4 ZIP, older archives and earlier renderer outputs are preserved in Git and the historical website downloads.

## Validate the standalone archive

Place `ARCHIVE_SHA256.txt` alongside the ZIP. Check the compressed archive before extracting, then run the validator from the extracted directory. Use the declared Python dependencies and Python 3.12 or newer.

```sh
sha256sum -c ARCHIVE_SHA256.txt
unzip RAWDOG-v1.1.0.zip
cd RAWDOG-v1.1.0
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/validate_release_candidate.py --archive-only
```

Full source-backed validation of the extracted archive uses the separately obtained Barrett input. Include the independently obtained GPM pulse table to run that source comparison as well.

```sh
python scripts/validate_release_candidate.py --archive-only \
  --barrett-table1 /path/to/barrett_table1.csv --gpm-ecsv /path/to/toas.ecsv
```

[Barrett input, mapping and checksum](BARRETT_VALIDATION_INPUT.md)

The archive mode validates the internal manifest and file checksums, frozen evidence and retained figure inputs, source/measurement/reference joins, scientific calculations, and regeneration of the Phase C and D products. Without the optional Barrett input, it verifies the packaged Phase B tables and explicitly skips Phase B source regeneration and the Barrett comparison. Test output distinguishes scope explicitly. Historical ZIP CRC and exact bytes, checks across the v1.0.1–1.0.2 withdrawal history, Git-tree comparison, browser workflows and production endpoint checks require the appropriate checkout or site. Use the optional `--gpm-ecsv /path/to/toas.ecsv` to check the input data separately from the packaged maxima. [GPM input and verification](PHASE_B_DATA_DICTIONARY.md)

## Build and verify

Use the exact approved source commit named in the release manifest. Run in a complete Git checkout with Python 3.12 or newer, the declared dependencies, the public web r26 baseline and the external Barrett validation input. The private reviewed development commit is recorded for audit and is outside the publication ancestry.

```sh
python scripts/validate_release_candidate.py
python scripts/test_phase_b.py --barrett-table1 /path/to/barrett_table1.csv --gpm-ecsv /path/to/toas.ecsv
python scripts/test_phase_c.py
python scripts/test_phase_d.py
python scripts/test_scoped_release.py
node scripts/check_presentation.js
node scripts/check_phase_d_web.js

python scripts/build_release_candidate.py --commit HEAD --barrett-table1 /path/to/barrett_table1.csv --output /tmp/rawdog-1.1.0-a
python scripts/build_release_candidate.py --commit HEAD --barrett-table1 /path/to/barrett_table1.csv --output /tmp/rawdog-1.1.0-b
cmp /tmp/rawdog-1.1.0-a/RAWDOG-v1.1.0.zip /tmp/rawdog-1.1.0-b/RAWDOG-v1.1.0.zip
(cd /tmp/rawdog-1.1.0-a && sha256sum -c ARCHIVE_SHA256.txt)
```

The build stages the exact Git tree, checks the public ancestry and protected scientific-product hashes, regenerates all three product layers and validates the web files against recorded browser inputs. The manifest names the commit and environment, lists input and output hashes, and references the browser and scientific check records. The outer checksum applies to the ZIP itself. Inside the ZIP, `release/1.1.0/SHA256SUMS.txt` covers the manifest and all other members.

## Website preview and browser acceptance

In the complete Git checkout, run `python scripts/serve_preview.py --port 8000` and open [http://127.0.0.1:8000](http://127.0.0.1:8000). Use `?catalog=v1.0.4` for the historical site mode and `?phase-b=1` for the older normalized view. The v1.1.0 archive link targets the corresponding GitHub release asset and resolves publicly once the asset is published.

Point `RAWDOG_PLAYWRIGHT` at the installed Playwright package if it is outside the checkout. `RAWDOG_BROWSERS` can select Chromium, Firefox and WebKit. Set `RAWDOG_RELEASE_ARCHIVE` to an absolute ZIP path to exercise the exact final download against a locally supplied asset without publication.

```sh
node scripts/accept_release_browser.cjs /tmp/rawdog-r27-browser
python scripts/validate_release_candidate.py --browser-exports /tmp/rawdog-r27-browser
```

The desktop and 390 × 844 viewport workflows verify saved downloads, filters, reference links, source and measurement permalinks and historical views. Browser engine and mobile hardware coverage are recorded separately.

## Historical reconstruction

| Retained inputs and limitation | Implication |
|---|---|
| Frozen v1.0.4 snapshot, tag, ZIP and checksums | Published v1.0.4 archive reproduction belongs at its tag. Current docs would change the older archive recipe's inputs. The v1.1.0 packager does not invoke that packager. |
| Legacy pre-publication summary/measurement masters are incomplete | The current public evidence and transformation inputs suffice for present release products. The original data ingestion cannot be reconstructed end-to-end. |
| Retained Gaia density grid and CMD input exist. The original query that populated the Gaia cache is unavailable. | The published CMD background and source-specific choices are preserved. The historical query and original parent Gaia cache cannot be independently regenerated from this repository. |
| Frozen FK5 table JSON records Astropy 7.2.0. Current regression dependency is 8.0.1. | Scientific coordinate equivalence passes. The exact historical JSON regeneration differs at floating-point precision. This check runs separately. |
| Frozen sky and CMD figures were rendered under historical settings, with published web r26 PDFs reporting Matplotlib 3.10.8. | No figures are regenerated during candidate packaging. Scientific CMD selections remain unchanged. Current Matplotlib 3.11.2 checks do not imply legacy figure byte equivalence. |
| Legacy deployed index and source JSON are retained. The old generation helper does not recreate all deployed bytes from published CSVs. | The deterministic Phase D website projection regenerates independently from the retained inputs. The older site generation gap remains historical. |

[Historical reproduction workflow](REPRODUCING.md) · [Historical release notes](RELEASE_NOTES.md)

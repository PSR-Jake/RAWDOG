# RAWDOG Phase D website and reproducibility

Phase D is a buildless static development website. It preserves the v1.0.4 artifacts, Phase B–C scientific views and the sky and CMD figures. The [user guide](USER_GUIDE.md) is the entry point. Operational field definitions and scientific methods remain in the [Phase C dictionary](PHASE_C_DATA_DICTIONARY.md), [Phase B dictionary](PHASE_B_DATA_DICTIONARY.md), [astrometric methods](TABLE_COORDINATES_FK5_J2000.md), and [figure methodology](PLOTTING_METHODS.md). The [published data dictionary](DATA_DICTIONARY.md) and [release history](RELEASE_NOTES.md) apply to historical downloads.

## Local review

Import the verified Phase D branch on its exact Phase C base and run from the checkout root.

```bash
python3 scripts/build_phase_d.py --check
python3 scripts/serve_preview.py --port 8000
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). This starts a local static HTTP server. The website requires HTTP to fetch same-origin files. No backend, API key, node dependencies or catalog data conversion is necessary for preview. The npm dev entry runs the same server. Use `?catalog=v1.0.4` for the historical table or `?phase-b=1` for the existing Phase B preview.

## Data flow and contracts

- `scripts/build_phase_d.py` projects the frozen ledger and normalized Phase B and C products into `assets/phase-d-v1/`. It makes one compact system index and one index for each measurement view. The active view loads on demand and source-level scientific detail is lazy by stable source token. The existing catalog bundle supports the old table, original evidence and figure join. Exports fetch the corresponding authoritative CSV and select exact identifiers in screen order.
- Numeric projections preserve the source CSV strings. The browser converts values only for comparison and display. Long identifiers stay strings. Missing source fields are omitted from display JSON. Full exports retain the exact empty fields and recorded values. `source_id`, `radio_record_id`, `measurement_id`, and `product_id` retain their Phase C meaning.
- The sole website alias supplement is AR Scorpii, linked to the existing AR Sco `source_id` and Marsh et al. 2016, opening paragraph. The Phase C alias table is preserved. The browser distinguishes the published distance method from the statistic used to describe uncertainty. In M04669 the latter is a dynesty posterior with unspecified endpoint probability, while the method is a two-component SED, never a geometric distance. These presentation qualifications leave all scientific inputs and choices intact. [Alias provenance CSV](../data/phase-d-v1/search_aliases.csv)
- `xray_direct_flux_view.csv` adds the structured `absorption_convention` and `absorption_evidence` columns to the Phase C direct flux routes. The convention comes from the specific route's original model wording and evidence location. M04371/M04372 follow the unabsorbed flux calculations in de Ruiter et al., Swift XRT Methods. M04778 follows Imbrogno et al., Table C1 and the cflux convention. A route without a documented convention is unknown. [Original route table](../data/phase-c-v1/generated/xray_direct_flux_routes.csv)
- Full source permalinks `#source=<encoded source_id>` continue to work. A specific record adds `&record=<encoded section identifier>`, e.g. `science-radio-R0081`, `science-xray-M06052`, `science-direct-M04778` or `science-pol-<record_id>`. Figures use the original source ID mapping. No historical download path redirects to a development product.

## Reproduction and checks

```bash
python -m pip install -r requirements.txt pandas
python scripts/build_phase_b.py --check
python scripts/build_phase_c.py --check
python scripts/build_phase_d.py --check
python scripts/test_phase_b.py --gpm-ecsv /path/to/authors/toas.ecsv
python scripts/test_phase_c.py
python scripts/test_phase_d.py
node scripts/check_presentation.js
node scripts/check_phase_d_web.js
phase_d_output="$(mktemp -d)"
python scripts/build_phase_d.py --output "$phase_d_output"
(cd "$phase_d_output" && sha256sum -c SHA256SUMS.txt)
diff -rq assets/phase-d-v1 "$phase_d_output"
```

See the [Phase D report](../RAWDOG_Phase_D_Report.md) for browser fixtures, exact CSV outcomes, visual evidence and the legacy coordinate renderer limitation. The new generator touches only its output directory. Run legacy scientific regeneration in a separate checkout. [Historical reproduction guide](REPRODUCING.md)

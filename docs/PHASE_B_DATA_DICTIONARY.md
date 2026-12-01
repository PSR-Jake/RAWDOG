# Phase B measurement schema

Development schema **1.0.0** uses RAWDOG **v1.0.4** as its frozen evidence baseline. The [machine-readable field specification](../data/phase-b-v1/schema.json) lists each column, type, unit or unit field, enumeration where applicable, and primary key. CSVs use UTF-8 and blank for unknown or inapplicable. An explicit zero is a measurement. Numeric precision reflects the original representation and documented transformations.

## Products and joins

| Generated file | Key | Grain |
|---|---|---|
| [Radio measurements](../data/phase-b-v1/generated/radio_measurements.csv) | `record_id` | One row per historical radio summary plus selected member ledger radio records and explicitly separated ILT quantities |
| [Polarization measurements](../data/phase-b-v1/generated/polarization_measurements.csv) | `record_id` | One row per selected ledger polarization entry or independently qualified compound subrecord |
| [X-ray measurements](../data/phase-b-v1/generated/xray_measurements.csv) | `measurement_id` | All 58 baseline luminosity or status records |
| [Coordinates](../data/phase-b-v1/generated/coordinates.csv) | `source_id`, `coordinate_product` | Sky, website table and retained epoch-2000 input positions |
| [Review register](../data/phase-b-v1/generated/review_register.csv) | `issue_id` | The historical register and development corrections annotated by their nature |
| [Correction register](../data/phase-b-v1/generated/correction_register.csv) | `record_id` | Source-backed previous and corrected representation with rationale and validation suite |
| [Preview observations](../data/phase-b-v1/generated/radio_observations_preview.csv) | `observation_id` | Same 32 columns and 100 observation IDs as the historical table, with development corrections |
| [Preview emission JSON](../data/phase-b-v1/generated/emission_evidence.json) | `systems[].source_id` | Development display projection, grouped by source |
| [Identifier registry](../data/phase-b-v1/identifier_registry.json) | observation ID or pair of measurement IDs | Retired ID and qualified duplicate relationships |

Join `source_id` to the v1.0.4 source summary and measurement IDs to the frozen ledger. Join `reference_keys` and other explicit reference-key fields to `rawdog_references.csv`. Multikey fields use semicolons. Gaia IDs are strings. For instance, R0081 remains R0081 and its evidence remains M04740. A suffixed `record_id` is a projection key for a quantity within a compound record. It does not assign a new identifier to the underlying scientific evidence. `R0078:1s` traces to M04345. The legacy row number is qualified by its ingestion batch and has no independent uniqueness across batches.

## Radio

- `observable`, `statistic`, and `scope` separate physical quantity, aggregation, and observing context. Per-beam brightness uses `uJy beam-1`. Flux density uses `uJy`. Fluence, when present, uses `uJy s`. Prefix changes preserve the per-beam or time-integrated dimension.
- `value`, `range_low/high`, and `limit_value` represent different numerical shapes. `censoring` names upper or lower limits. A reported peak envelope has no censoring. Blank fields in an unavailable row are neither zero nor a limit. `time_resolution_s` and `event_count` apply to the stated measurement and statistic.
- `original_*` preserves ledger units, values, limits, offsets and descriptors where supplied. `publication_*` can retain a quantity before a pre-existing ledger conversion, such as the GPM amplitudes in Jy. `legacy_*` retains the published catalog summary where it used a different display value or association.
- `standardized_error_*` uses the original uncertainty scaled to the output unit, provided the central value and measurement definition match. `adopted_error_*` records the error used in the existing summary. For R0058 these are 5.7 and 5.8 μJy. `compilation_numerical_inflation` distinguishes true, false and unknown. A quoted asterisk alone does not establish an increase. V1084 Her image RMS is separate from the detection limit.
- `publication_detection_status`, the publication statistic and definition, `rawdog_evidence_class`, its rationale status, and `flux_to_uncertainty_ratio` remain separate. The ratio uses the matching scalar original error for flux density. It is withheld for nonmatching, censored, range, asymmetric and per-beam measurements. Unavailable rationale remains flagged. Barrett Table 1 can classify a source as detected while a catalog row retains a marginal Stokes-I evidence label.
- `frequency_reference_ghz` does not follow automatically from band edges. The reference type, nominal center, nominal bandwidth and low/high bounds role are separate. Derived nominal endpoints are center ± half bandwidth. A reported or legacy range can be numerically represented without establishing good-channel or effective coverage. The secondary compilation frequency has its own fields.
- `time_mjd` preserves the original digits. `time_mjd_precision_days` gives the last displayed place. `time_iso` may be a date, a time without known scale, or a UTC timestamp for the four verified Coppejans start MJDs. `time_scale`, source evidence and original text identify the convention. Multiple observation dates stay in text unless separable by evidence.

The radio table has multiple grains. Filter `record_origin=observation_summary` to recover the original observation set. Source, observation and ledger-linked rows can share observations, especially the ILT range and its constituent peaks. A join is not proof that these rows are independent.

## Polarization

`observable` separates polarization fraction, polarized flux density, polarized brightness, Stokes and correlation observables, handedness, and text-only context. Percentage inputs are scaled to fractions. A signed fraction, its sign convention and reported RCP/LCP are separate fields. The code does not infer a Stokes V sign from handedness, an intensity from a fraction, or a fraction from a polarized flux. Where one ledger entry gives multiple limits, each projected row retains its original measurement ID and pulse context. Linear-polarization upper limits have an unsigned representation independently of a paper’s signed circular convention.

## X-ray

`record_kind` distinguishes scalar, interval, censored, distance-normalization, and unavailable rows. A normalized `value` is in erg s⁻¹. Values represented originally in units of 10³⁰ erg s⁻¹ and log₁₀ units are transformed using their original representation. If a logarithmic input includes errors, exponentiate each endpoint before taking the linear differences. `normalization_*` contains the coefficient or model-dependent threshold range of a published distance-dependent expression. It does not supply a scalar at an arbitrary adopted distance.

`energy_type` separates finite energy bands, bolometric results and unknown band context. Numerical energy endpoints refer to the original integration band. Component and spectral model remain separate. `published_distance_pc` identifies a paper assumption or historical context as qualified by `distance_role`. `existing_distance_input_*` links to a distance already used in the ledger. M06052 and M06053 are distinct routes and remain separate. No record is moved into a common energy band.

## Astrometry and history

The released coordinate strings are retained in the development output. `frame`, `equinox`, and `reference_epoch` have independent semantics. The Gaia native astrometry uses ICRS/J2016.0. Most FK5 table coordinates inherit an already-released epoch-2000 input and apply a frame transformation. U Gem retains its pre-qualified FK5 input. GPM J0715 uses a position-only Gaia solution, with a frame conversion at the native J2016.0 epoch. ASKAP J1448 has an unknown astrometric epoch and qualified frame alignment. Original column names and evidence IDs remain blank when historical documentation cannot identify them.

`issue_nature` adds a category to the historical issue record while preserving its state, severity and original rationale. “Development review” items record proposed release-candidate changes. They do not close historical issues. The identifier registry retains R0080 as retired and records unresolved independence of both AR UMa metadata pairs.

## Rebuild and review

From a checkout of the development branch, run the following. Use an isolated directory to stage an additional build.

```sh
python scripts/build_phase_b.py --check --barrett-table1 /path/to/barrett_table1.csv
python scripts/build_phase_b.py --barrett-table1 /path/to/barrett_table1.csv --output /tmp/rawdog-phase-b-check
python scripts/test_phase_b.py
node scripts/check_presentation.js
python -m http.server 8000 --bind 127.0.0.1
```

Open [the Phase B preview](http://127.0.0.1:8000/?phase-b=1) on the development checkout. The default page and all versioned v1.0.4 files serve the original baseline. The preview’s row and dialog use the same generated scientific data, and original evidence remains available in the source evidence section.

The base generator uses the Python standard library. The test suite uses the existing Astropy dependency. For the independent GPM regression, download the authors’ [toas.ecsv](https://zenodo.org/api/records/21386095/files/toas.ecsv/content) and run `python scripts/test_phase_b.py --gpm-ecsv /path/to/toas.ecsv`. The fixture digest and cited source locations are versioned in [radio_context.json](../data/phase-b-v1/radio_context.json).

See the [Phase C development dictionary](PHASE_C_DATA_DICTIONARY.md) for the additive adopted-distance, luminosity, core-catalog and observation-provenance views.

The full Phase B build uses the separately obtained [Barrett Table 1 validation input](BARRETT_VALIDATION_INPUT.md). The standard regression reports a skip for source regeneration when this input is absent.

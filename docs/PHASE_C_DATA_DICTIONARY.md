# RAWDOG Phase C development data dictionary

Phase C schema 1.0.0 adds research products beside the frozen v1.0.4 and Phase B. The reproducible views are under [data/phase-c-v1/generated](../data/phase-c-v1/generated/). The [machine-readable schema](../data/phase-c-v1/schema.json) defines column types, units, nullability, keys and status values. The [implementation report](../RAWDOG_Phase_C_Report.md) gives the literature decisions, regression results and coverage.

## Keys, values and provenance

- `source_id` joins member systems across all tables. Keep identifiers, including 19-digit `gaia_dr3_id`, as strings.
- `observation_id` is a legacy R identifier when available. A Phase B radio `record_id` or Phase C `radio_record_id` can also be an M identifier or a qualified R identifier such as `R0078:1s`. A qualified record is a distinct representation and can share observations or pulses.
- `measurement_id` and fields naming measurement IDs join to `data/v1.0.4/rawdog_measurements.csv`. `reference_keys` and related fields join to `rawdog_references.csv`. A semicolon separates lists of keys and flags. The `evidence_location` field points into the primary source where available.
- The CSV encoding is UTF-8. An empty field is null. Boolean literals are `True` and `False`. Numerical zero is a value. Availability, classification, detection status, and censoring are separate. A censored value is a bound with its own field and convention. Its confidence level may be null.
- Source evidence is kept in v1.0.4. Phase B publishes the standardized representations and corrections. Phase C publishes the preferred inputs, derivation decisions and calculated values in separate fields or tables. Read the [Phase B dictionary](PHASE_B_DATA_DICTIONARY.md) for inherited measurement fields.

## Table guide

| File | Grain and primary key | Joins and scientific use |
|---|---|---|
| `adopted_distances.csv` | One per member, `source_id` | Preferred input, uncertainty convention, rationale, baseline and historical CMD distance. |
| `distance_evidence.csv` | One distance evidence row, `distance_measurement_id` | Normalized pc values, endpoints, original measurement text and method. Includes conditional, assumed and model-dependent evidence. |
| `rawdog_systems_core.csv` | One per member, `source_id` | Coordinates, classification, timing, distance, qualified magnetic quantities, coverage and counts. |
| `source_aliases.csv` | One alias per member, `source_id` + `alias` | Aliases are useful for lookup. Join scientific products on `source_id` after resolving the name. |
| `radio_luminosities.csv` | One evaluated normalized record, `product_id` | `RAD:<radio_record_id>`. Contains eligible rows and reasons for withholding other rows. |
| `radio_alternative_distances.csv` | One record evaluated at an alternative distance, `product_id` | `RAD:<radio_record_id>@<distance_measurement_id>`. `default_product_id` links to the same radio measurement. |
| `radio_analysis_sample.csv` | One eligible representative per qualified context, `product_id` | Strict subset of the full radio view. Filter by compatible scope, statistic, frequency, state and censoring. |
| `radio_image_brightness.csv` | One image-brightness assessment, `radio_record_id` | Original observable and units, standardized per-beam measurement, any point-source result and required observational justification. |
| `radio_measurement_relationships.csv` | One radio representation, `record_id` | Input IDs, context and equivalence keys, relationships and confidence in independence. |
| `xray_measurements.csv` | One Phase B X-ray record, `measurement_id` | Exact copy of the Phase B product, including missing statuses and distinct components. |
| `xray_luminosities.csv` | One evaluated Phase B X-ray record, `measurement_id` | All original and standardized columns plus distance evaluation, assumptions, shared inputs and withholding reasons. |
| `xray_direct_flux_routes.csv` | One band- and model-specific route, `product_id` | `XFLUX:<flux_measurement_id>`. Joins the ledger flux and related luminosity via measurement IDs. |
| `observing_programs.csv` | One primary observing or archival analysis programme, `program_id` | Facility, literature location, selection, context and parent-sample status. |
| `radio_survey_provenance.csv` | One radio representation, `radio_record_id` | A documented or unknown programme link, frequency, detection status and compilation role. |
| `eligibility_report.csv` | One withholding or exclusion reason, `domain` + `input_id` | X-ray input IDs are ledger measurement IDs. Radio input IDs join to the radio relationships. |

`statistics.json` reports coverage by scientific grain. `aru_ma_setup_duplicate_relationships.json` preserves the two Phase B unresolved AR UMa pairs and their qualifications. `SHA256SUMS.txt` verifies the generated files.

## Distances and the core table

The scoped DR2 interpretation records distinguish `highest_density_interval` for exact-source `result_flag=1` modes and 68% HDIs from quantiles used in other releases. The DR2 prior scale `M02230` is retained in the frozen ledger and correction register, outside the distance selections. `M04047` is typed `literature_quoted` with the Wörpel Table 1 uncertainty convention as recorded. `M00857` remains excluded-counterpart evidence. [Reviewed source fields](https://dc.zah.uni-heidelberg.de/tableinfo/gdr2dist.main) · [Scoped interpretation input](../data/phase-b-v1/dr2_provenance.json)


`distance_pc` and `preferred_distance_pc` are scalar inputs only where adopted. `distance_lower_pc` and `distance_upper_pc` are absolute endpoints in pc. Read `distance_uncertainty_representation` and `distance_uncertainty_convention` together. Posterior quantiles, reported intervals or offsets, one-sided bounds and absent uncertainty have distinct representations. Distance evidence retains the original limits, assumptions and literature location even where evidence is excluded from adoption. `alternative_distance_count` counts evidence rows. It has no implication of statistical independence. `adoption_rationale`, `counterpart_qualification` and `missing_distance_reason` record why a scalar was used or withheld. Historical `cmd_distance_*` columns describe the published CMD input and its relationship to the adopted distance.

The core table uses the Phase B released coordinate product with `coordinate_frame`, `coordinate_equinox` and `coordinate_epoch` separate. Native and transformation details remain available in Phase B `coordinates.csv`. Time units are hours for orbital period and seconds for WD spin, intermediate-polar beat and radio recurrence. Magnetic columns refer separately to mean photospheric, polar, local emission and radio emission region fields, in MG or G as named. The core carries the existing compatible adopted input where available. Resolved detail and evidence remain accessible in the authoritative ledger. The catalog class, magnetic subclass and WD-host confidence are source-level catalog labels.

The core table’s availability flags describe documented evidence. For example, `has_radio_upper_limit` can include an original bound, while `has_eligible_radio_upper_limit` requires an eligible intensity bound. `has_reference_normalized_radio_luminosity` indicates coefficients without a preferred distance. Radio counts distinguish legacy observations, eligible representations, context groups and recommended representatives. X-ray and polarization counts describe data records. `ledger_measurement_count` includes all fields for the member and excludes the 74 excluded-counterpart rows.

## Radio luminosities

The isotropic-equivalent spectral luminosity is \(L_\nu = 4\pi d^2S_\nu\) in erg s⁻¹ Hz⁻¹. Frequency-scaled \(\nu L_\nu\) is in erg s⁻¹. It expresses a reference-frequency value, without frequency integration or beaming correction. Phase C uses 1 pc = 3.08567758149 × 10¹⁸ cm, 1 µJy = 10⁻²⁹ erg s⁻¹ cm⁻² Hz⁻¹ and 1 GHz = 10⁹ Hz. `frequency_reference_type`, `frequency_reference_source` and `frequency_evidence_location` identify the frequency used. A qualified nominal reference is distinct from an effective frequency. Frequency bounds retain their own type. A record can support \(L_\nu\) while lacking the reference for \(\nu L_\nu\).

- `flux_value_ujy`, `flux_range_low_ujy`, `flux_range_high_ujy` and `flux_limit_ujy` are total-intensity input forms. `censoring` and `publication_detection_status` preserve evidence status independently of derivation eligibility, including marginal cases. Output columns retain the matching value, lower and upper range endpoints or limit.
- Fields beginning `lnu_` or `nu_lnu_` and containing `_at_1kpc_` are computational coefficients. Scale by \((d/1000\,\mathrm{pc})^2\) for an explicit scenario. For `reference_normalization_only`, absolute columns and physical `distance_pc` are empty. An eligible bound remains conditional on the distance.
- Read `observable`, `statistic`, `scope`, `emission_category`, `time_resolution_s`, `integration_s`, `event_count` and `emission_state` together. `epoch_text` retains reported context. If MJD and calendar date disagree, the calendar export is null and `time_qualification` records the conflict. `unspecified` is a usable physical measurement with no confidently assigned scope. Pulse maxima depend on sampled pulse counts and observing cadence.
- `flux_error_*_ujy` gives established scalar errors or quoted offsets with their conventions. `reported_offset_*_ujy` preserves original offsets, including the AR Sco envelope. `range_low_error_ujy` and `range_high_error_ujy` describe individual range endpoints if supplied. `*_flux_only_error_*` scales the quoted flux error at fixed distance. `*_distance_only_*` evaluates the indicated value, endpoint or bound at a distance endpoint and has no joint luminosity confidence interpretation.
- The generator allows a joint statistical error, \((\sigma_L/L)^2=(\sigma_S/S)^2+4(\sigma_d/d)^2\), only for verified independent small symmetric statistical inputs. No current record meets the explicit combination gate. Separate sensitivities and the uncertainty status remain available. An absent uncertainty never enters the calculation as zero.

Image eligibility is observation-specific. `conversion_status=eligible` requires a documented unresolved-source measurement or point-source sensitivity. Use `assumption`, `resolution_note` and `evidence_location` for justification. Image values, limits and RMS are in µJy beam⁻¹. Original uncertainty offsets use `original_image_unit`. `image_rms_origin` distinguishes quoted noise from an inferred RMS using a reported threshold. An RMS on its own stays a noise statistic. The same physical pulse can be measured at different integration times. Polarized intensity, fluence and ambiguous or disputed amplitudes remain evidence without a total-intensity luminosity.

## Shared inputs and research selection

`equivalence_group_id` links rows known to reuse the same primary measurement where the relationship can be established. `observation_group_id` groups by source, primary literature and documented epoch or observing context. An uncertain date, broad semester, sampled pulse set or unresolved publication bucket may not identify a unique physical exposure. `relationship_role`, `independence_status` and `parent_record_id` identify repeated representations, reimaging, pulse ensembles, events and subsamples. `rows_per_observation_group` counts representations in the full view and is repeated on its alternatives.

The recommended sample keeps at most one record per qualified context. It omits unresolved epochs, conflicting calendars, secondary/repeated representations, aggregates and subsampled measurements. Among otherwise eligible rows, it prefers continuum and then an original catalog observation ID. Ties use the stable radio record ID. The rule ignores brightness. It may omit scientifically usable data when observation-level matching is incomplete. Targeted work can go back to the full table and verify the exposures, epochs and relationships. The 628 Phase B polarization records are measurement representations and may share those inputs. The nominal AR UMa duplicates retain their two ambiguous relationships.

## X-ray products

The standardized evidence preserves linear erg s⁻¹ and the original logarithmic, scaled, interval, limit or unavailable representation. Energy range (`energy_low_kev`, `energy_high_kev`), band type, model/component, absorption convention, epoch and emission state remain distinct. Use compatible bands, absorption conventions and states for scientific comparison.

For `rescaled`, `rescaling_factor` is \((d_\mathrm{adopted}/d_\mathrm{original})^2\). Publication and RAWDOG input distances are distinct. An `existing_retained` row already evaluated at the adopted distance has factor 1 and preserves its existing uncertainties. `at_adopted_*` gives the rescaled or retained scalar, endpoints or bound. Model limit alternatives use `at_adopted_model_limit_low_erg_s` and `at_adopted_model_limit_high_erg_s`; they are model-dependent thresholds. A conditional or distance-dependent model whose normalization cannot be verified stays in the standardized evidence. `uncertainty_status` records incomplete or undivided published errors. Where available, endpoint fields give adopted-distance sensitivity at fixed luminosity normalization. The printed published errors are retained with the original inputs.

The direct flux table applies \(L_X=4\pi d^2F_X\) with the named model, finite band, original confidence convention and flux M identifier. Its separate flux and distance errors follow the original inputs. `observation_group_id` links related direct and luminosity-based results, including model alternatives or the existing YZ Cnc and GLEAM-X routes. A group includes shared inputs and gives no independent detection count.

## Survey provenance

`program_context`, `target_selection` and `parent_sample_status` qualify targeted, discovery, archival and follow-up observations. Primary or secondary publication status is tracked at record level. Ridder measurements from the authors’ VLASS work have an archival programme link, and compiler-only entries attempt a link through the primary work or remain unresolved. The programme and eligibility tables include the existing QS Vir and YZ Cnc Stokes-I non-detections without adding systems.

Publication and detection selection, incomplete coverage of nondetections and parent target lists, frequency and sensitivity differences, intermittency, observing state and unequal sampling prevent a catalog detection fraction from estimating population occurrence. The default radio view helps with documented duplicate handling within the catalog. Quantitative sample completeness requires separate parent-sample evidence.

## Reproduction

Run from the repository root after importing the Phase C branch on its documented Phase B base. The generator uses the standard library and existing repository code. Astropy is needed for the scientific regression suite. The example script uses pandas.

```bash
python -m pip install -r requirements.txt pandas
python scripts/build_phase_b.py --check
python scripts/build_phase_c.py --check
python scripts/test_phase_c.py
python examples/phase_c_usage.py
phase_c_output="$(mktemp -d)"
python scripts/build_phase_c.py --output "$phase_c_output"
(cd "$phase_c_output" && sha256sum -c SHA256SUMS.txt)
diff -rq data/phase-c-v1/generated "$phase_c_output"
```

For the preceding Phase B regression with authors’ pulse data, see [Phase B test and reproduction notes](PHASE_B_DATA_DICTIONARY.md). The public snapshot, CMD policies, figures and existing website data paths remain the compatibility baseline. Development products live under their versioned path for inspection and later website integration.

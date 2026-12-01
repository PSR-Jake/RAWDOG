# RAWDOG scientific user guide

RAWDOG v1.1.0 (website web r27) uses the Phase C adopted distances and scientific products, with Phase B normalization and the v1.0.4 evidence ledger. Start with the [catalog](https://psr-jake.github.io/RAWDOG/#catalog), [Radio Explorer](https://psr-jake.github.io/RAWDOG/#radio-explorer), [X-ray Explorer](https://psr-jake.github.io/RAWDOG/#xray-explorer) or [downloads](https://psr-jake.github.io/RAWDOG/#downloads). The historical 1.0.4 release remains available through its original download paths and [historical table](https://psr-jake.github.io/RAWDOG/?catalog=v1.0.4#catalog).

## Find a system or measurement

1. In Systems, enter a canonical name, documented alias, Gaia DR3 identifier or stable source ID. Spaces, letter case and alternate minus glyphs are normalized. Search reports all matches to the text. Select the intended system.
2. Open a source to see distances and alternatives, astrometry, timing, magnetic components, and radio, polarization and X-ray evidence. The original evidence section retains the literature and counterpart records. Selecting Evidence M… opens that ledger measurement. Historical observation R… opens the released summary.
3. Radio and X-ray also accept their record IDs. An address containing `#source=` opens a source. A record link adds a named anchor and opens the associated record. Select an article key to open the preferred literature link.

Class and the presence of radio or X-ray data in the system table describe the system. Use a measurement explorer when a filter must apply to each individual measurement. The sky map and CMD respond to System filters when enabled. The CMD keeps its own released distance choices.

## Select comparable radio measurements

Choose **Continuum / time-averaged**, set a frequency interval and choose **Reference frequency** to match stated or qualified nominal reference values. Select the **Flux density** observable to restrict to rows recorded as flux density. Whether to include qualified image conversions, upper bounds, or only publication-reported detections depends on the analysis. Select **Reported or nominal band overlap** to match documented endpoints and inspect their provenance. Nominal bounds describe tuning. Old unverified bounds require the separate inclusive option. The unknown-reference option deliberately keeps records without a reference frequency.

The **Conservative measurement selection** contains 141 representations. It reduces documented repeat representations and shared contexts. It includes 67 unspecified emission categories, 85 unknown publication detection statuses, 19 upper limits, 4 marginal signals, 53 missing numerical reference frequencies and 10 coefficient-only records. Those categories overlap. Study design, signal criteria, and independently verified exposures need additional selection. **Full radio evaluation view** exposes all 354 rows and their eligibility reasons.

Use the emission category and statistic to distinguish an individual pulse peak, a maximum among sampled pulses, a burst-averaged value and continuum. The source dialog retains the integration time and pulse count when supplied. The polarization view preserves fractional circular and linear values, Stokes intensities, handedness, sign conventions and bounds, with distinct units. Intensity rows associate polarization only through a shared input measurement identifier.

## Read luminosities, upper limits and distances

The radio spectral luminosity Lν is in erg s⁻¹ Hz⁻¹. The frequency-scaled quantity νLν is in erg s⁻¹ at the stated or qualified reference frequency. For a source without an adopted distance, the separate 1 kpc columns are coefficients. An explicit distance scenario scales a coefficient by (d / 1 kpc)². The adopted-distance columns remain empty for such systems. An alternate ILT J1101 or GLEAM-X distance gives a new calculation for the same input. Use the separate alternative-distance CSV or the open record.

Read the observable, censoring, publication status, and RAWDOG evidence labels independently. A stated upper or lower limit appears as a bound with its reported confidence where available. A blank or unavailable datum carries no implied limit. Distance-only luminosity endpoints hold the flux or published luminosity normalization fixed. Unreported flux or distance errors are unknown. The separate per-beam and flux cells in details document when a measurement supports an unresolved point-source interpretation.

For X-rays, the main view preserves published representation and distance, standardized luminosity, evaluated luminosity, energy band, model, absorption, and epoch. A retained evaluation already uses the adopted distance. A direct flux route has its own input and its own absorption convention. Linked routes may share an exposure. For example, YZ Cnc M06052 uses a rounded published luminosity and M06053 uses the model flux. Compare compatible bands, conventions, states and times. Band overlap is a search filter and performs no band conversion.

## Download and reproduce selections

| View | Filtered file contract | Join keys |
|---|---|---|
| Systems | One row per matching member, with all 43 core fields | `source_id` |
| Radio intensity | Exactly the matching evaluations with all 110 fields | `product_id`, `source_id`, `radio_record_id`, linked ledger IDs |
| Polarization | Exactly the matching Phase B polarization rows with all columns | `record_id`, `measurement_id`, `source_id` |
| X-ray | Exactly the matching 103-field luminosity and status rows | `measurement_id`, `source_id`, related and distance input IDs |
| X-ray direct flux | Complete Phase C direct flux fields plus absorption convention and its evidence location | `product_id`, `flux_measurement_id`, `related_luminosity_measurement_id` |

Filtered exports keep the order of the explorer and raw values, numerical precision, blank fields, and full CSV headers. They do not aggregate records from the same source. Import identifiers, especially Gaia DR3 IDs, as strings. An empty valid selection exports a header only. Use the full downloads for alternatives, evidence and relationship tables. [Phase C dictionary](PHASE_C_DATA_DICTIONARY.md) · [Phase B dictionary](PHASE_B_DATA_DICTIONARY.md)

Run the [seven executable Phase C examples](../examples/phase_c_usage.py) from the repository root with `python examples/phase_c_usage.py` after installing pandas. They load the core, join bands on source ID, select comparable continuum measurements, preserve pulse and burst inputs, distinguish absolute and coefficient luminosities, handle limits and alternate distances, use the conservative selection, and recover original measurements and references. Use date and emission state for any claim of contemporaneity. [Candidate reproduction commands](RELEASE_CANDIDATE.md)

## Known limitations

RAWDOG compiles literature. Published target lists and sensitivities are incomplete, and observations differ in frequency, state, cadence, depth and instrumentation. Publication and discovery selection favor detections. A detection fraction computed from RAWDOG cannot estimate the intrinsic radio-emitting fraction of white dwarfs or cataclysmic variables. Use programme provenance for qualified subsets and obtain parent target lists and sensitivities separately for selection-function work.

The 315 historical open items span evidence interpretation, judgment, access, data and reanalysis needs, known limitations, documentation and ingestion defects. Phase B retains statuses and adds issue-nature classifications and separate implemented corrections. Source details expose both. Documented scientific limitations include the disputed ILT pulse amplitude, unverified J1912 image conversion, ASKAP J1448 calendar/MJD conflict, AR UMa duplicate relationships, distance model dependence, absent reference frequencies, incomplete joint uncertainties and incomplete parent samples. [Review table](../data/phase-b-v1/generated/review_register.csv) · [Correction register](../data/phase-b-v1/generated/correction_register.csv) · [Phase C report](../RAWDOG_Phase_C_Report.md)

## Citation and versions

Zhao, J. (2026). RAWDOG: RAdio White Dwarf catalOG (v1.1.0). [https://github.com/PSR-Jake/RAWDOG](https://github.com/PSR-Jake/RAWDOG)

RAWDOG is a literature-based compilation. Please cite RAWDOG and the original scientific publications for the measurements, adopted properties and derived-quantity inputs you use. The catalog citation does not replace those original citations. Citation is scholarly practice and voluntary for original material under CC0.

| When citing | How to find the inputs |
|---|---|
| Individual measurements | Open the measurement in the explorer for original paper links and evidence IDs. In the archive, use its reference keys or join its M IDs to `rawdog_measurements.csv`, then join `reference_key` to `key` in the [reference manifest](../data/v1.0.4/rawdog_references.csv). |
| Adopted properties | Open the source's property or distance evidence. The core table identifies selected input IDs. For distance use `adopted_distances.csv` and `distance_evidence.csv`, including `distance_measurement_id` and `distance_reference_keys`. |
| Radio luminosity | Radio detail shows separate measurement and distance references. In `radio_luminosities.csv`, use `reference_keys` and `input_measurement_ids` for the measurement, and match `distance_measurement_id` to `distance_evidence.csv` for the distance. Alternative rows identify their own distance input. A 1 kpc coefficient has no adopted distance. |
| X-ray luminosity | Use the reported luminosity or flux, its references and the display or table links to the distance evidence and spectral model. Cite the distance for a rescaled luminosity or direct-flux route. |

Record the version, table path, record IDs and archive checksum for an exact analysis. Cite v1.0.4 and its repository when using a frozen historical artifact. [Release documentation](RELEASE_1.1.0.md) · [Licensing and source credits](../LICENSING.md)

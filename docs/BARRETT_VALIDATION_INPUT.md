# Barrett Table 1 validation input

The 44 Barrett et al. observation summaries and their published-statistic provenance are part of the scientific distribution. The separate Table 1 transcription used to verify those outputs is maintained as an external input. Obtain the reviewed CSV separately from the maintainer or prepare it locally using Table 1 in [Barrett et al. (2020), arXiv v2](https://arxiv.org/abs/2004.11418v2) and [Advances in Space Research](https://doi.org/10.1016/j.asr.2020.04.007). Keep the input outside the checkout and outside release or review bundles.

| CSV column | Source and format |
|---|---|
| `observation_id` | Match source name or alias, VLA semester, band, and Stokes I and uncertainty to each of the 44 historical observation rows with `radio_reference_keys=Barrett+20`. Use the RAWDOG observation ID. |
| `published_name_or_catalog_alias` | The source label for that row of the preprint. For exact spelling and spacing, use the part of the shipped normalized row’s `publication_evidence_location` between the Table 1 prefix and the final semester and band. Confirm the label against the printed row, carrying it through continuation rows. |
| `semester`, `band` | Table 1 semester and single-letter band, as printed. |
| `stokes_i_ujy`, `stokes_i_error_ujy` | The two integer values in Table 1's Stokes I column, in microjanskys. |
| `reported_composite_statistic` | The final published S/N column, retaining the decimal and any leading `>`. This is the paper's composite statistic. |

The header is exactly the columns above in this order. Use an ordinary UTF-8 CSV. Canonical verification sorts by observation ID and serializes a CSV with the specified header and LF line endings. The SHA-256 of that canonical input is `c85f022ade92084f060839729e032f3156b78fcfafdc5cd234830409fc62d107`. The reader checks the seven-column schema, nonempty fields, 44 unique IDs and canonical digest. The generator joins those IDs to every Barrett summary and verifies Stokes I and its uncertainty before attaching the publication statistic and provenance. Use the normalized observations' provenance solely to resolve row identity and spacing. Check the numerical input against the original Table 1.

From the Git checkout, regenerate the full Phase B output and check it against the versioned products with `python scripts/build_phase_b.py --check --barrett-table1 /path/to/barrett_table1.csv`. From the standalone archive, add the same flag to the archive-only validator for full source-backed Phase B validation. Standard archive validation reports the Barrett input comparison and independent Phase B regeneration as skipped, while checking the packaged checksums and published-statistic provenance. [Release validation commands](RELEASE_1.1.0.md#validate-the-standalone-archive)

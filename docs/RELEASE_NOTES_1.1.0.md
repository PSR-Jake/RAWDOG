# RAWDOG v1.1.0 release notes

**Catalog v1.1.0 · website web r27.**

## Scientific additions

- Typed radio observables, distinct pulse and continuum statistics, censoring, flags, dates and frequency references. The 353 normalized radio entries preserve original evidence and provide corrections for the ASKAP J1745 image peak, Hewitt frequency setup, and YZ Cnc and SU UMa dates. The published versus compiled error conventions remain inspectable. There are 40 source-backed correction entries.
- The 59-system core has 43 columns and links to adopted distances, timing, field, identifiers and evidence. There are 51 preferred distances. GLEAM-X adopts the 380 pc SED value and ASKAP J1745 adopts 322 pc. ILT retains its Gaia geometric posterior with a separate 333 pc alternative. No adopted scalar replaces the model scenarios for ASKAP J1448 or GPM.
- 354 radio evaluations, including 305 eligible for Lν, 274 with absolute luminosity and 31 coefficient-only at 1 kpc. 163 have eligible reference-frequency scaling. The 141 conservative representatives reduce documented shared contexts and repeated representations. Polarization has 628 records and coordinates have 175 provenance records.
- 58 standardized X-ray luminosity/status rows, with 33 distance evaluations and three previously evaluated measurements retained at their adopted distance. Three additional direct flux routes preserve band, absorption and shared-input identities. Original intervals, model normalizations and limits remain available.
- Programme and survey provenance, image-brightness eligibility, alternative distances and record relationships support selection with provenance.

## Website and documentation

System, Radio and X-ray Explorers expose qualified scientific quantities, exact filtered CSVs and stable source and record links. Version labels distinguish catalog v1.1.0, web r27, the scientific schemas and the historical evidence. The radio filter layout and scientific notation work on desktop and narrow viewports. The release documentation groups current methods, migration guidance, evidence and testing.

## Compatibility and limits

The v1.0.4 snapshot, ZIP, figures and checksums retain their bytes. All 100 historical observation IDs, 7,219 original evidence IDs and 672 reference IDs remain intact. The 323-item historical review register includes 315 open items of several types. The disputed ILT amplitude, J1912 image conversion, ASKAP J1448 calendar/MJD mismatch and AR UMa duplicate relationships remain qualified. Missing frequencies, incomplete joint uncertainties and missing parent survey samples remain visible.

RAWDOG is a literature compilation with heterogeneous sensitivity, observing frequency, state and cadence. A computed catalog detection fraction cannot establish an intrinsic population fraction.

[Migration and corrected product paths](MIGRATION_1.1.0.md) · [Build and archive validation](RELEASE_1.1.0.md) · [Historical changelog](RELEASE_NOTES.md)

The release includes standalone archive validation and an explicit citation policy for original measurements, adopted properties and derived-quantity inputs. Jiaqi Zhao is the sole catalog author and maintainer. [Citation and provenance](USER_GUIDE.md#citation-and-versions) · [License scope and source credits](../LICENSING.md)

The scoped DR2 correction records the exact-source `result_flag=1` posterior modes and 68% highest-density intervals. Her 1's `M02230` prior scale remains traceable in the ledger and correction register. It is outside the interpreted distance selections. `M04047` uses its literature quotation. The archive provides the reviewed Barrett measurements and their provenance. [External Table 1 validation input](BARRETT_VALIDATION_INPUT.md)

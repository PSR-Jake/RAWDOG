# RAWDOG v1.1.0 publication gates

**Review stage · prepared for maintainer approval.** The v1.1.0 archive and web r27 carry the reviewed scientific values, the authorized DR2 provenance corrections and the external Barrett input policy. The release manifest identifies the exact final source commit. [Release and archive validation](RELEASE_1.1.0.md) · [Scientific user guide](USER_GUIDE.md)

## Licensing and redistribution review

The proposal licenses only original RAWDOG software under MIT and dedicates RAWDOG's rights in its original catalog contributions under CC0 1.0. The credits distinguish source-provided values and assets in mixed files. Normal scientific citation is requested for the catalog and original evidence. [License scope and exact source credits](../LICENSING.md)

| Material | Verification and disposition for approval |
|---|---|
| RAWDOG code, metadata and derived products | Both official texts are present. Scope is by original contribution. Confirm that Jiaqi Zhao can grant the terms, including any applicable institutional or third-party rights, before publication. Authorship is Jiaqi Zhao alone. |
| ESA Gaia and the retained CMD background | ESA archive terms and Gaia release acknowledgements apply to the upstream material. The package retains the binned 220 × 230 density and provenance, without the individual background-star cache. The historical Gaia TAP query and selection remain unrecoverable. Review the retained Gaia fields, binned grid and figure uses under the credited terms. [ESA archive terms](https://www.cosmos.esa.int/web/esdc/terms-and-conditions) · [Background provenance](../data/v1.0.4/cmd_background_provenance.json) |
| Bailer-Jones, CDS and SIMBAD | Retained record-specific facts, the EDR3 CC BY 4.0 grant and applicable source credits. A broad DR2 dataset redistribution license was not verified. The release uses the limited selections reviewed by the maintainer. [Source notices](../LICENSING.md#source-credits) |
| Literature measurements and Rose pulse supplement | Rose CC BY 4.0 source credit remains. The 350 Barrett ledger rows and published-statistic provenance remain. The dedicated Table 1 transcription is outside the archive and clean public history. [External validation input](BARRETT_VALIDATION_INPUT.md) |
| Retained figures and branding | The project logo and historical figure artifacts are outside the two new grants as whole artifacts. Keep historical notices and retained Gaia, published distance and radio-position credits. Source code, reference links and transformed scientific products are packaged. Publisher PDFs, third-party figure originals, the upstream GPM ECSV and the raw Gaia background-star cache are outside the new archive. |

## Approval record

| Gate | Status |
|---|---|
| Scientific data | Reviewed values retained. The final build verifies protected product hashes and the scoped DR2 updates. |
| Archive | Candidate accepted. Review the final checksums and standalone validation in the publication-readiness report. |
| Website | Chromium and Firefox desktop and narrow acceptance recorded. Safari and mobile hardware are untested. Confirm final web r27 preview. |
| Version and authorship | v1.1.0 and web r27, Jiaqi Zhao as sole catalog author and maintainer. |
| License | MIT and CC0 scopes implemented for review. The scoped attribution notices and external-input treatment are staged for final publication approval. |
| Citation | DOI-free v1.1.0 citation and original-source guidance staged. |
| DOI and deposit | Deferred until a catalog paper warrants reconsideration. |
| GitHub release and production deployment | Await explicit publication authorization. |

After approval, merge the exact reviewed source, create `v1.1.0` at that commit, attach the verified archive and checksum sidecars to the GitHub release, and deploy web r27. Verify the production archive against the approved SHA-256 and retest downloads, source and record links, citation/credits and historical downloads. The revised site directs downloads to the v1.1.0 GitHub release asset. No DOI registration or Zenodo deposit is part of this release workflow.

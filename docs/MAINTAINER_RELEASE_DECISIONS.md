# RAWDOG maintainer decisions for v1.1.0

**Decision draft for the unpublished v1.1.0-rc1 candidate.** The following choices require explicit maintainer approval before public release.

## Original software

Scope the software license to RAWDOG code the maintainers can license, including the Python, JavaScript and CSS written for the project. Identify third-party material and retain its notices or separate terms. Review ownership and any contribution terms before adding a root software license.

| Option | Practical effect |
|---|---|
| MIT | Permissive reuse, modification and redistribution with the copyright and permission notice retained. Short terms and no express patent grant in the text. [MIT text](https://opensource.org/license/mit) |
| BSD-3-Clause | Permissive reuse with source and binary notice obligations and a specific non-endorsement clause. No express patent grant in the text. [BSD-3-Clause text](https://opensource.org/license/bsd-3-clause) |
| Apache-2.0 | Permissive redistribution with explicit contributor patent terms and termination provisions. Retain required notices, mark modified files and carry applicable notice content. [Apache-2.0 text](https://www.apache.org/licenses/LICENSE-2.0.html) |

MIT and BSD-3-Clause keep compliance simple for most research code. Apache-2.0 is an option if the maintainer values an explicit patent grant and accepts the extra notice duties. Institutional and contributor permissions determine which choices are available.

## Data, figures and third-party evidence

For independently authored catalog metadata, documented compilation structure and derived quantities under RAWDOG's control, consider CC BY 4.0 if attribution is required as a license condition, or CC0 if rights holders want to waive applicable rights as far as possible. A granular reuse statement can distinguish the original additions from third-party inputs. No blanket license is assigned in the candidate. [Creative Commons database guidance](https://wiki.creativecommons.org/index.php/Frequently_Asked_Questions#Frequently_asked_questions_about_data_and_CC_licenses) · [CC0 FAQ](https://wiki.creativecommons.org/CC0_FAQ)

| Included or referenced material | Attribution and review before publication |
|---|---|
| Original RAWDOG normalization, selection decisions, provenance, derived luminosities and documentation | Confirm rights holders and precisely define what the data terms cover. Preserve the provenance links for the source measurements and methods. |
| Literature-reported measurement rows, transcribed uncertainty or table context | Keep original reference keys, record IDs and evidence locations. Evaluate any substantial extraction, quotations, copied table content or third-party database terms on the source level. Publisher article licenses vary. The candidate packages RAWDOG's evidence records rather than copies of papers. |
| Gaia releases and published geographic/photometric selections | Preserve mission, DPAC and release acknowledgement and citations. Identify Gaia DR2/EDR3/DR3 and exact provenance of retained density and coordinate inputs. Review the terms applicable to the retained data and figures via the original providers before granting broader reuse rights. [Gaia DR3 credits](https://gea.esac.esa.int/archive/documentation/GDR3/Miscellaneous/sec_credit_and_citation_instructions/) · [Gaia EDR3 credits](https://gea.esac.esa.int/archive/documentation/GEDR3/Miscellaneous/sec_credit_and_citation_instructions/) · [ESA archive terms](https://www.cosmos.esa.int/web/esdc/terms-and-conditions) |
| Bailer-Jones EDR3 distances and any CDS/VizieR/SIMBAD metadata | Cite the author data set and the paper, preserve the catalog designation I/352 and median/quantile convention, and confirm any dataset or service reuse terms for redistributed selections. [VizieR I/352](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/352) |
| GPM author pulse data | The raw `toas.ecsv` is a separately retrieved test dependency. It is outside the candidate archive. Cite the data record and check its attached terms before redistribution. The reproduced summary maxima retain the author-data source key. [Authors’ data](https://zenodo.org/records/21386095) |
| Sky/CMD figures and logo | Retain the frozen rendered figures and input credits. Confirm rights for the retained Gaia background, other third-party inputs, and artwork before assigning public reuse terms. No new figures or raw publisher assets were introduced. |
| Optional third-party package dependencies | Respect each dependency's license. The candidate archive ships dependency requirements and source code rather than copies of browser engines or libraries. |

## Creator and contributor metadata

Set creator and contributor lists separately for the scientific dataset and code, with approved order. Obtain confirmation of each person's display name, affiliation, optional verified ORCID, and dataset or software role. Record agreed contributions with fields such as Conceptualization, Data curation, Software, Validation, Visualization and Documentation when applicable. Keep acknowledgements for surveys, archives and original publications. The candidate has a nested [draft CITATION.cff](../release/1.1.0-rc1/CITATION.cff) with visible placeholders. Its placement prevents it from being presented as the repository’s approved root metadata. [Citation File Format](https://citation-file-format.github.io/)

### Citation text for review

- **Project** — [Approved creators]. RAWDOG — RAdio White Dwarf catalOG. [Project repository](https://github.com/PSR-Jake/RAWDOG). Accessed [date]. A concept DOI may be added after approval.
- **Data release** — [Approved data creators]. [Approved year]. RAWDOG catalog, version [approved version] [dataset]. [Approved archive publisher and version DOI]. Identify the product path and checksum for an exact analysis.
- **Software** — [Approved software authors]. [Approved year]. RAWDOG catalog tooling, [version or tag] [software]. [Repository commit or approved software archive DOI].
- **Evidence** — Cite original radio, X-ray, distance and survey papers and data records relevant to the reported result. The catalog citation identifies the compilation and derivations.

## Proposed publication sequence

1. Approve the scientific, web and archive review items and select the release version. Resolve rights, approved credits, author order and citation metadata.
2. Decide whether Zenodo or an institutional archive will hold the scientific files. Prepare a draft with the approved frozen data archive, manifest and checksums. A **version DOI** identifies the exact cited release. A **concept DOI** identifies the evolving dataset family and ordinarily resolves to the latest version. [Zenodo versioning](https://zenodo.org/help/versioning) · [Zenodo deposit guidance](https://help.zenodo.org/docs/deposit/create-new-upload/)
3. If approval covers archival preparation, reserve a DOI only as needed for the approved files and citation. Check version and checksums after any metadata edit and immediately before publication. Publish the approved archive only after separate public authorization.
4. For the approved software release, merge the reviewed branch, tag only the final approved commit, and publish the signed-off GitHub release. GitHub releases are code version and asset records. An optional GitHub–Zenodo integration archives the software repository and can mint software DOIs, distinct from the curated dataset deposit. [GitHub citation and archiving guidance](https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content)
5. Deploy the approved site as a separate action. Verify production UI, rollback point, historical download checksums and live persistent links. If the site or files differ from the approved checksums, resolve before announcing the release.

## Approval record

| Gate | Status |
|---|---|
| Scientific data approval | Pending maintainer review |
| Website approval | Pending maintainer review |
| Archive approval | Pending maintainer review |
| Version approval | Pending maintainer review |
| License approval | Pending rights-holder and maintainer review |
| Authorship approval | Pending contributor confirmation |
| Citation approval | Pending verified metadata |
| DOI approval | Pending archive and attribution decision |
| GitHub publication approval | Pending explicit authorization |
| Production deployment approval | Pending explicit authorization |

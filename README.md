<p align="center">
  <img src="assets/logo.svg" width="96" height="96" alt="RAWDOG dog and white-dwarf star logo">
</p>

<h1 align="center">RAWDOG</h1>

<p align="center">
  <strong>RAdio White Dwarf catalOG</strong><br>
  Radio observations and evidence for white-dwarf systems.
</p>

<p align="center">
  <a href="https://psr-jake.github.io/RAWDOG/"><strong>Browse the catalog →</strong></a> ·
  <a href="https://github.com/PSR-Jake/RAWDOG/releases/download/v1.1.0/RAWDOG-v1.1.0.zip">Download v1.1.0</a> ·
  <a href="PROJECT_GUIDE.md">Project guide</a>
</p>

| Systems | Radio observations | Evidence records | References |
| :---: | :---: | :---: | :---: |
| **59** | **100** | **7,219** | **672** |

**Catalog v1.1.0 · website web r27** · historical evidence snapshot v1.0.4

Search and compare systems, inspect radio and X-ray evidence, and explore the sky map and Gaia color–magnitude diagram. Individual records include their reported bands, uncertainties, limits and references.

Literature-selected sample with heterogeneous coverage. Host confidence and classification qualifications are documented per source.

## Data & documentation

| Resource | Links |
| --- | --- |
| Catalog data | [v1.1.0 release assets](https://github.com/PSR-Jake/RAWDOG/releases/tag/v1.1.0) · [Scientific tables and documentation](docs/RELEASE_1.1.0.md) · [Historical v1.0.4](data/v1.0.4/) |
| Scientific methods | [Figures](docs/PLOTTING_METHODS.md) · [CMD distance adoption](docs/CMD_REVISION_WEB_R13.md) · [Coordinates](docs/TABLE_COORDINATES_FK5_J2000.md) · [Radio / X-ray](docs/EMISSION_COLUMNS_WEB_R10.md) |
| Development | [Project guide](PROJECT_GUIDE.md) · [Reproduce & validate](docs/REPRODUCING.md) · [Version history](docs/RELEASE_NOTES.md) |

## Local preview

Run from the repository root, then open <http://localhost:8000/>.

```sh
python -m http.server 8000 --bind 127.0.0.1
```


## Citation

Zhao, J. (2026). RAWDOG: RAdio White Dwarf catalOG (v1.1.0). [https://github.com/PSR-Jake/RAWDOG](https://github.com/PSR-Jake/RAWDOG)

RAWDOG is a literature-based compilation. Please cite RAWDOG and the original scientific publications for the measurements, adopted properties and derived-quantity inputs you use. The catalog citation does not replace those original citations. Citation is scholarly practice and voluntary for original material under CC0.

Use the article links in a measurement or source detail, or join the reference keys in the CSVs to the [reference manifest](data/v1.0.4/rawdog_references.csv). For derived quantities, cite the input observations and the adopted distance or model where applicable. [Scientific citation guide](docs/USER_GUIDE.md#citation-and-versions) · [CITATION.cff](CITATION.cff)

## Licensing

Jiaqi Zhao is the sole catalog author and maintainer. Original software is offered under [MIT](LICENSE). RAWDOG's original catalog contributions are offered under [CC0 1.0](LICENSE-CC0). Third-party material has its own terms and provenance. [Scope and source credits](LICENSING.md)

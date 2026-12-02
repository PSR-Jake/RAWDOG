<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/rwdcat-wordmark-dark.jpg">
    <img src="assets/rwdcat-wordmark.png" width="320" alt="RWDCat logo, a cat batting a radio-emitting white dwarf">
  </picture>
</p>

<h1 align="center">RWDCat</h1>

<p align="center">
  <strong>Radio White Dwarf Catalog</strong><br>
  A literature-curated catalog of radio observations of white dwarf systems and related candidates, including detections, marginal signals, and upper limits.
</p>

<p align="center">
  <a href="https://psr-jake.github.io/rwdcat/"><strong>Browse the catalog →</strong></a> ·
  <a href="https://github.com/PSR-Jake/rwdcat/releases/tag/v1.1.0">Download v1.1.0</a> ·
  <a href="PROJECT_GUIDE.md">Project guide</a>
</p>

| Systems | Radio observations | Evidence records | References |
| :---: | :---: | :---: | :---: |
| **59** | **100** | **7,219** | **672** |

**Catalog v1.1.0** · historical evidence snapshot v1.0.4

Search by name, alias, Gaia DR3 ID, or sky coordinates (cone search), inspect radio/X-ray/polarization measurements, explore the interactive sky map, Gaia CMD, and scatter plots, and download machine-readable CSV tables.

The sample is literature-selected and observing coverage varies, so the catalog detection fraction cannot estimate the intrinsic detection fraction. Host confidence and classification qualifications are documented per source.

## Data & documentation

| Resource | Links |
| --- | --- |
| Core tables | [Master systems CSV](data/phase-c-v1/generated/rawdog_systems_core.csv) · [Radio luminosities CSV](data/phase-c-v1/generated/radio_luminosities.csv) · [Polarization CSV](data/phase-b-v1/generated/polarization_measurements.csv) · [X-ray luminosities CSV](data/phase-c-v1/generated/xray_luminosities.csv) |
| Releases & methods | [v1.1.0 release](https://github.com/PSR-Jake/rwdcat/releases/tag/v1.1.0) · [User guide](docs/USER_GUIDE.md) · [Data dictionary](docs/DATA_DICTIONARY.md) · [Plotting methods](docs/PLOTTING_METHODS.md) · [Coordinates](docs/TABLE_COORDINATES_FK5_J2000.md) |
| Development | [Project guide](PROJECT_GUIDE.md) · [Reproduce & validate](docs/REPRODUCING.md) · [Version history](docs/RELEASE_NOTES.md) |

> *Note:* Frozen `v1.0.x`–`v1.1.0` data files and figure archives retain their original filenames (`rawdog_*`) for reproducibility and checksum stability.

## Local preview & checks

```sh
npm run dev    # local preview at http://127.0.0.1:8000/
npm run check  # verify coordinates, cone search, CSV export, and asset links
```

## Contributing

Found a newly published radio-emitting white dwarf, an updated measurement, or a correction?
- [Suggest a new system](https://github.com/PSR-Jake/rwdcat/issues/new?template=new-system.yml)
- [Report a correction](https://github.com/PSR-Jake/rwdcat/issues/new?template=correction.yml)

## Citation

Zhao, J. (2026). *RWDCat: Radio White Dwarf Catalog* (v1.1.0). [https://github.com/PSR-Jake/rwdcat](https://github.com/PSR-Jake/rwdcat)

RWDCat is a literature-based compilation. Please cite RWDCat and the original scientific publications for the measurements, adopted properties, and derived-quantity inputs you use. The catalog citation does not replace those original citations. Citation is scholarly practice and voluntary for original material under CC0.

Use the article links in each Source Sheet, or join the reference keys in the CSVs to the [reference manifest](data/v1.0.4/rawdog_references.csv). [Scientific citation guide](docs/USER_GUIDE.md#citation-and-versions) · [CITATION.cff](CITATION.cff)

## Licensing

Jiaqi Zhao is the sole catalog author and maintainer. Original software is offered under [MIT](LICENSE). RWDCat's original catalog contributions are offered under [CC0 1.0](LICENSE-CC0). Third-party material has its own terms and provenance. [Scope and source credits](LICENSING.md)

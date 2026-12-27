# Sources, licences and credits

The code in this repository is under the MIT licence (see `LICENSE`). The database, and the data files in `build/`, are not covered by it.

**The database as a whole is offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**, because it includes CC BY 4.0 data. If you reuse it, credit this project and the Estonian and GeoNames sources below.

| Source | Used for | Licence | Where the licence is stated |
| --- | --- | --- | --- |
| National Library of Latvia, *Latvian National Bibliography (metadata): books 2025. Retrospective bibliography* | 251,582 books | CC0 | [LNB Data Portal](https://dati.lnb.lv/en/dataset/retrospective_bibliography), for the series that [the files](https://dom.lndb.lv/data/obj/1655471.html) belong to |
| Kruusmaa, K., Tinits, P., Nemvalts, L., *Curated Estonian National Bibliography: books*, version 7 | 3,343 books, plus typeface and links for others | CC BY 4.0 | [Zenodo, doi:10.5281/zenodo.22205912](https://doi.org/10.5281/zenodo.22205912) |
| Federbusch, M., Stachowiak, R., Lehmann, J., *Metadata of the "Verzeichnis der im deutschen Sprachraum erschienenen Drucke"*, Staatsbibliothek zu Berlin, 2025 | 979 books, plus links for others | CC0 | [Zenodo, doi:10.5281/zenodo.15167939](https://doi.org/10.5281/zenodo.15167939) and [Hugging Face](https://huggingface.co/datasets/SBB/VD-Metadata) |
| GeoNames | place names and coordinates | CC BY 4.0 | [GeoNames readme](https://download.geonames.org/export/dump/readme.txt) |

Licences checked on 27 December 2026. None of these institutions has reviewed or endorsed this project.

## What was changed

- Estonian and German records were limited to books published or printed in Latvia, matched against the Latvian records, and merged or added. The original record is kept in `external_records.all_fields`.
- Place names were standardised and linked to GeoNames places.
- Typeface, spelling, script and some dates were partly worked out by rule or by a statistical model. The `*_basis` columns say how each value was reached.
- `build/enb_latvia.tsv` and `build/vd_latvia.parquet` are the Latvian rows of the Estonian and German files. `build/geo_LV.txt` and `build/geo_LV_alt.txt` are GeoNames data for Latvia.

## What is left out, and why

The library's records include about 33,000 book summaries (MARC field 520), nearly all for books published since 1990. Many read like the publishers' own descriptions. The library's CC0 statement covers the library's rights, but may not cover texts written by others, so the public copy leaves summaries out. They can be read in the library's own files.

Records from Libris, the Swedish union catalogue, are not included. [Libris](https://libris.kb.se/en/about) says that the Swedish national bibliography and authority records are freely available, and that the rest includes data from external sources. No licence was found that clearly covers the records on books printed in Latvia.

No scans, covers or book texts are included, only links to them.

## People

The data names authors, translators and others, some of them living, as the library catalogues do. If an entry about you is wrong, please open an issue.

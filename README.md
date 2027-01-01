# gramatu-db

A database of books published in the territory of modern Latvia, from the first presses to today, in all languages. It is built to follow how Latvian printing changed: the move from Gothic to roman type, the spelling reforms, and where and in which languages books were printed.

It currently holds 255,904 books in one SQLite file. **Download it from [Releases](../../releases)**; it is too large to keep in the repository itself.

## Try it

Unzip the download and open it with any SQLite tool, such as [DB Browser for SQLite](https://sqlitebrowser.org/), or:

```sql
-- Gothic and roman type in Latvian books, by decade
select year/10*10 as decade,
       sum(typeface like 'gothic%') as gothic,
       sum(typeface = 'roman') as roman,
       sum(typeface is null) as unknown
from books
where language = 'lav' and year between 1800 and 1945
group by decade;
```

| Table | What it holds |
| --- | --- |
| `books` | title, year, language, typeface, spelling, publisher, printer and more |
| `book_places`, `places` | where each book was published and printed, with coordinates |
| `contributors`, `subjects`, `notes` | names, subject terms and the catalogues' notes |
| `external_records` | the Estonian and German catalogue records, and the book each one matches |
| `scan_checks`, `corrections` | books checked on scans, and corrections applied |
| `about` | sources, methods and caveats |

## Before you draw conclusions

- **An empty `typeface` means unknown, not roman.** The library notes Gothic type, but not always.
- `typeface`, `spelling`, `script`, places and year each have a `*_basis` column. Values marked "inferred" were worked out by rule or by a statistical model and can be wrong.
- `spelling` still uses broad values (`old`, `mixed`, `reformed`). The finer stages that will replace them for Latvian are defined in [docs/spelling-stages.md](docs/spelling-stages.md).
- Some records modernise the title, which hides old spelling, mostly in Latvian titles of about 1919–1925 and Russian titles before 1918.
- Foreign-language books before 1830 are far from complete.
- `possible_duplicate_of` flags likely duplicates. None have been removed.

The `about` table has the details.

## Corrections

Corrections are welcome, especially typeface and spelling seen on a scan. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Rebuilding

The scripts read files from the current directory, so run them inside `build/`. Install the packages in `requirements.txt` first, and download the four XML files from the [National Library of Latvia](https://dom.lndb.lv/data/obj/1655471.html).

```
for f in 40896840 40895279 41022883 40896946; do python3 extract.py $f.xml $f.jl; done
python3 build.py                                                      # gramatu_db.sqlite, Latvian records
python3 merge.py gramatu_db.sqlite merged.sqlite enb_latvia.tsv vd_latvia.parquet
python3 enrich.py merged.sqlite enriched.sqlite                       # spelling and typeface
python3 make_release.py enriched.sqlite ../dist/gramatu_db.sqlite     # public copy, zipped
```

## Licence

Code: MIT. Database: CC BY 4.0. The sources, their licences and the credits to give are in [SOURCES.md](SOURCES.md).

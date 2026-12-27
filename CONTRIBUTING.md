# Correcting the database

The database is rebuilt from library files, so a fix made directly in the SQLite file would be lost at the next build. Corrections live in `corrections/*.csv` and are applied to every build.

Add one line per value to `corrections/corrections.csv` and open a pull request. If you would rather not edit a file, open an issue with the same details.

| Column | What to write |
| --- | --- |
| `record` | The catalogue record: `lnb:` + `books.lnb_id`, or `enb:` / `vd:` + `external_records.external_id`. Do not use `books.id`, which changes between builds. |
| `field` | `title`, `title_modern`, `year`, `language`, `typeface`, `spelling`, `publisher`, `printer` or `extent` |
| `old_value` | The value in the database now; leave empty if there is none |
| `new_value` | The right value |
| `evidence` | How you know: a link to a scan, or a printed catalogue and page |
| `contributor` | Your name or GitHub login, if you want credit |

For example, a book seen on a scan to be set in Gothic type:

```
lnb:NBA02-000012345,typeface,,gothic,https://gramatas.lndb.lv/...,your-login
```

`typeface` is one of `gothic`, `gothic (part)`, `gothic with some roman`, `gothic with some cyrillic`, `roman`. `spelling` is one of `old`, `old (part)`, `mixed`, `reformed`.

To check your lines, run them against a copy of the database:

```
python3 build/apply_corrections.py copy_of_gramatu_db.sqlite
```

It changes nothing if any line has a problem, and lists every problem it finds. Applied corrections are recorded in the database's `corrections` table.

By contributing you agree that your corrections are released under CC0 and your code under the MIT licence.

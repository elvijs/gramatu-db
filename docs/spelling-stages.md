# Stages of Latvian spelling

The stages used to describe how Latvian books were spelled, adopted on 1 January 2027 ([issue 7](https://github.com/elvijs/gramatu-db/issues/7)). The build does not use them yet: the `spelling` field still holds `old`, `old (part)`, `mixed` and `reformed`. [Issue 8](https://github.com/elvijs/gramatu-db/issues/8) starts that change.

The evidence behind this page is in a longer [literature review](https://claude.ai/artifact/VjykcFsQ4KboQ3fKJ9yTJd), which may need access from its owner.

## The stages

A stage describes **what is printed in the book**, not the rules in force that year. Typeface is a separate field.

| Stage | Rough dates | What the page shows | Can a title show it? |
| --- | --- | --- | --- |
| **Early** | before 1631 | No settled system; each author spells differently | No. Assign it by date (9 dated books) |
| **Old** | 1631 to about 1936 | `w`, `sch`, `ee`, and `h` for long vowels: *Widsemes*, *mahziba* | Yes, in about 88% of titles of 1876–1907 |
| **Society** | 1884 to about 1908 | Roman type, `v`, `z`, `ee`; a comma under `s`, `z`, `c` for š, ž, č; long vowels marked only in some endings | Sometimes. The catalogue drops the comma: *Latveesu* |
| **Transitional** | about 1908 to 1930 | `v`, `š`, `ž`, `č`, but `ee` where modern spelling has `ie`: *Dzeesmineeki* | Only if it has an `ee` word |
| **Reformed** | 1908 onwards | `ie`, `v`, `š`, `ž`, `č`, and a macron on long vowels | Yes, if it has an `ie` word |

Two further labels:

- **`old (doubled)`** is an optional sub-label of Old, for books that double consonants after short vowels in Latvian words (*wissi*, *labba*). This was usual until about 1875. Doubles in foreign names do not count, because they lasted much longer.
- **`other`** is for spellings outside the stages: an author's own system (Biezbārdis's geometry, 1874; Brīvzemnieks's folklore collection, 1881) and Latvian in Russian letters (the folk song collections of 1868 and 1873).

Society is named after the Riga Latvian Society. It agreed the new signs in part in 1876, but that year's volume still prints `sch`; they appear in its volumes of 1884–1901.

The standard history (Bergmane and Blinkena 1986) supports these turning points, but its summary names only two systems, old and new. Treating Society and Transitional as stages is this project's choice. The 1739 Bible is a turning point in the literature too, but its visible changes (small letters for common nouns, commas for slashes) cannot be seen in catalogue titles, so it is not a stage here.

## Labelling a book

1. Before 1631: Early.
2. `w`, `sch`, or `h` marking a long vowel: Old.
3. `ee` for modern `ie`, together with `v`, `š`, `ž` or `č`: Society before 1908, Transitional from 1908. Around 1908, decide from a scan: commas under the letters mean Society.
4. `ie`: Reformed.
5. Only `v`, `š`, `ž` or `č` from 1908 on, with no `ie` or `ee` word: "Transitional or Reformed". A title like this only rules out Old.
6. Signs of two stages that conflict: `mixed`.
7. No sign at all: leave it empty.

These rules are for Latvian words only. Loanwords and prefixes can contain `ee` in modern spelling, as in *reevakuācija*. A scan always outranks the title, because the catalogue modernises some titles.

## Example books

| Stage | Book | Checked on a scan? |
| --- | --- | --- |
| Early | *Enchiridion*, 1586 | One page, as a [facsimile in the 1986 book](https://gramatas.lndb.lv/viewerOpener?id=698722) (viewer page 296). The book was printed outside Latvia and is not in the database. No Early book in the database has been checked yet |
| Old | *Kristiga sahtiba*, 1898 (`lnb:LNC04-000517674`) | [Yes](https://gramatas.lndb.lv/periodika2-viewer/#issue:641148\|issueType:B) |
| Society | *Rakstu krājums* 9, 1894 | [Yes](https://gramatas.lndb.lv/viewerOpener?id=692084) |
| Transitional | *Aizejošais*, 1923 (`lnb:NBA02-000185632`) | [Yes](https://gramatas.lndb.lv/periodika2-viewer/#issue:651595\|issueType:B) |
| Reformed | *Ceplis*, 1928 (`lnb:NBA02-000155204`) | [Yes](https://gramatas.lndb.lv/periodika2-viewer/#issue:640048\|issueType:B) |

## How the current values map

For Latvian books:

| Now | Becomes |
| --- | --- |
| `old` | Early before 1631; Society for most of the Society's own volumes; Transitional for about 44 books; otherwise Old |
| `old (part)` | Unchanged |
| `mixed` | Transitional for about 100 books; stays `mixed` for about 160 with conflicting signs; the rest need rechecking |
| `reformed` | Reformed where `ie` is seen or the year is 1937 or later; otherwise "Transitional or Reformed" |

The last row matters most. Of 14,630 books of 1919–1936 now labelled `reformed`, 6,667 have no `ie` word in the title, so they could be Transitional. All counts come from a simple letter rule and are approximate.

## Other languages

- **Latgalian** needs its own list. It grew from Polish-based spelling, and the 1922 law left it out. A starting point is Polish-based, Skrinda's grammar (1908), the 1929 rules and the 2007 rules. This has not been tested on titles.
- **Russian** (1918) and **German** (1901) keep `old` and `reformed`.

## Official rules

Kept as reference, not as stages. The changes after 1922 mostly concern foreign words, and practice was uneven, so the year tells you the rule and not what a book printed. They belong in a separate field filled from the year.

| Date | Decision | Source |
| --- | --- | --- |
| 1876 | The Riga Latvian Society agrees on roman letters and single signs for š, ž, č, keeping `ee` | [Bergmane and Blinkena 1986][bb], pp. 24, 75 |
| June 1908 | The Society's meetings accept the new spelling, with `ie`; final project published in 1911 | [Stradiņš](https://www.vestnesis.lv/ta/id/179340); [Bergmane and Blinkena][bb], pp. 27–29 |
| 21 March 1919 | Soviet Latvian education commissariat, order 37: `š ž č` and macrons, but `ee` stays | [Bendiks 1969](https://periodika.lv/viewerOpener?id=54782776&isArticle=true), reprinting the order |
| 30 December 1920 | Government order: new spelling, with `ie`, in state offices and schools by 1 July 1921 | [Text](https://periodika.lv/viewerOpener?id=82492495&isArticle=true) |
| 24 May 1922 | Law: one spelling for all schools and offices; Latgalian exempt | [Text](https://periodika.lv/viewerOpener?id=84643497&isArticle=true) |
| 18 July 1922 | Rules under that law, again with `ie`: schools from 1 August 1922, offices from 1 January 1923 | [Treijs](https://www.vestnesis.lv/ta/id/77692) |
| 15 May 1936 | Daily newspapers must use the new spelling | [Vanags](https://www.lingvistiskakarte.lv/tag/musdienu_ortografijas) |
| 1938, 1939, 1940 | Simplified rules, then partly and finally fully withdrawn | [Paegle][pa] |
| 5 June 1946 | `ŗ` dropped; long vowels no longer marked in foreign words | [Paegle][pa] |
| December 1957 | `ch` becomes `h`; long vowels in foreign words marked again | [Paegle][pa] |

The `ee` books of the 1920s therefore did not follow the Republic's rules. Transitional spelling was a printing habit that began around 1908, when many readers objected to `ie`.

## Main sources

- A. Bergmane and A. Blinkena, *Latviešu rakstības attīstība*, 1986: [scan][bb]. Its history is on pp. 19–32. The pronunciation and punctuation chapters were searched, not read in full.
- A. Blinkena, [article of 1992](https://periodika.lv/viewerOpener?id=84648564&isArticle=true), for the doubled consonants and the later changes. First half read.
- University of Latvia language course: [old writing, with 1631 as a boundary](http://valoda.ailab.lv/latval/vidusskolai/literval/lit11.htm) and [1856–1888](http://valoda.ailab.lv/latval/vidusskolai/literval/lit15.htm)
- Vanags, Frīdenberga and Trumpa 2023, [on Mancelius's 1631 handbook as a turning point](https://www.journals.vu.lt/baltistica/en/article/download/39175/36731/105602)

[bb]: https://gramatas.lndb.lv/viewerOpener?id=698722
[pa]: https://www.apgads.lu.lv/fileadmin/user_upload/lu_portal/apgads/PDF/Valoda-nozime-forma/VNF-10/vnf_10-15_Paegle.pdf

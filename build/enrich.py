"""Step 4: fill in spelling and typeface where the evidence allows.
usage: python3 enrich.py in.sqlite out.sqlite   (needs scikit-learn; run beside spell.py)
Values already in the database are never overwritten, except spelling corrected from a scan."""
import re,shutil,sqlite3,sys,warnings
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from spell import OLDM,STRONG,clean
warnings.filterwarnings('ignore')
src,out=sys.argv[1:3]
shutil.copy(src,out)
db=sqlite3.connect(out);q=db.execute
CHECKED='2026-12-27'

# --- Latvian spelling from words the title rule cannot use on its own ---
def neutral(t):
  ws=[w for w in re.findall(r"[^\W\d_]+",clean(t).lower()) if len(w)>2 and not re.fullmatch('[ivxlcm]+',w)]
  return ' '.join(w for w in ws if not OLDM.search(w) and not STRONG.search(w))
rows=q("select id,title,spelling from books where language='lav' and script='Latin' and title is not null and year between 1900 and 1945 order by id").fetchall()
train=[(neutral(t),s=='old') for _,t,s in rows if s in('old','reformed')]
train=[r for r in train if r[0]]
model=make_pipeline(TfidfVectorizer(analyzer='char_wb',ngram_range=(1,5),min_df=3,sublinear_tf=True),
                    LogisticRegression(C=10,class_weight='balanced',max_iter=2000))
model.fit([r[0] for r in train],[r[1] for r in train])
todo=[(i,neutral(t)) for i,t,s in rows if s is None]
todo=[r for r in todo if r[1]]
for (i,_),p in zip(todo,model.predict_proba([r[1] for r in todo])[:,1]):
  s='old' if p>=.98 else 'reformed' if p<=.1 else None
  if s:q("update books set spelling=?,spelling_basis='inferred from title (statistical model)',spelling_evidence=? where id=?",(s,f'model score for old spelling {p:.3f}',i))

# --- Russian: old endings survive even where the cataloguer dropped the final hard sign ---
ROLD=re.compile(r'[іѣѳѵ]|ъ$|..[бвгджзклмнпрстфхцчшщ]аго$|яго$|^разс|^безс')
RMOD=re.compile(r'[а-яё][бвгджзклмнпрстфхцчшщ]$')
for i,t,y in q("select id,title,year from books where language='rus' and script='Cyrillic' and spelling is null and title is not null and year between 1918 and 1945").fetchall():
  w=[x for x in re.findall('[а-яёіѣѳѵ]+',re.split(r'\s=\s',re.sub(r'\[[^\]]*\]?',' ',t))[0].lower()) if len(x)>2 and x not in ('тобаго','чикаго')]
  old=[x for x in w if ROLD.search(x)]
  if old:q("update books set spelling='old',spelling_basis='inferred from title',spelling_evidence=? where id=?",(' '.join(old[:4]),i))
  elif y>=1940 and any(RMOD.search(x) for x in w):
    q("update books set spelling='reformed',spelling_basis='inferred from title (no final hard sign, 1940 or later)' where id=?",(i,))

# Belarusian titles coded as Russian were read as old Russian because of the letter і
q("update books set spelling=null,spelling_basis=null,spelling_evidence=null where language='rus' and spelling_basis='inferred from title' and (title glob '*[ўєґЎЄҐ]*' or title like '%Полацкім%')")

# --- German, by date of the 1901 reform; 1902-1906 is left open ---
q("update books set spelling='old',spelling_basis='inferred from date (before the 1901 German reform)' where language='ger' and spelling is null and year<=1901")
q("update books set spelling='reformed',spelling_basis='inferred from date (1907 or later, after the 1901 German reform)' where language='ger' and spelling is null and year>=1907")

# --- books looked at in the National Library's viewer: issue, typeface, spelling on the page ---
SCANS=[('641148','gothic','old'),('642035','gothic','old'),('642308','gothic','old'),('646536','gothic','old'),
 ('642918','gothic','old'),('644661','roman','old'),('651853','gothic','old'),('646080','gothic with some roman','old'),
 ('651595','roman','mixed'),('644854','roman','mixed'),('643495','roman','reformed'),('641381','roman','reformed'),
 ('640048','roman','reformed'),('649024','roman','reformed'),('646662','roman','reformed'),('645984','roman','reformed'),('640054','roman','reformed')]
q("create table scan_checks(book_id INTEGER REFERENCES books(id), typeface TEXT, spelling TEXT, link TEXT, checked_on TEXT)")
for issue,tf,sp in SCANS:
  ids=q("select id,link from books where link like '%issue:'||?||'%'",(issue,)).fetchall()
  assert ids,issue
  for i,l in ids:
    q("insert into scan_checks values(?,?,?,?,?)",(i,tf,sp,l,CHECKED))
    q("update books set typeface=?,typeface_basis='seen on scan',typeface_evidence=? where id=? and typeface is null",(tf,l,i))
    q("update books set spelling=?,spelling_basis='seen on scan',spelling_evidence=? where id=?",(sp,l,i))
q("create index ix_scan_checks_book_id on scan_checks(book_id)")

# --- typeface of Latvian books without a Gothic note ---
q("""update books set typeface='roman',typeface_basis='inferred (reformed spelling and no Gothic note in the catalogue)'
 where language='lav' and script='Latin' and typeface is null and spelling='reformed' and year between 1908 and 1945""")
q("alter table books add column typeface_estimate TEXT")
q("""update books set typeface_estimate='probably gothic' where language='lav' and script='Latin' and typeface is null and spelling='old' and year<=1945""")

ab={'step4_spelling':"Latvian titles without a telling word were scored by a model trained on the other 1900-1945 titles. Tested on titles it had not seen: 'reformed' right in about 98-99% of cases, 'old' in about 95-98% (below 90% for 1935-1944). Year of publication is not used. German spelling is set from the date only.",
 'step4_typeface':"Latvian, 1908-1945: reformed spelling and no Gothic note is read as roman (9 of 9 scans checked agreed). Old spelling and no note is only marked 'probably gothic' in typeface_estimate (7 of 8 works checked were gothic). typeface itself stays empty there.",
 'step4_modernised_titles':"Some records modernise the title. Before 1918 about a third of Russian titles lack the final hard sign the books must have had, so Russian books of 1918-1939 are not called reformed. Some Latvian titles around 1919-1925 are modernised too."}
for k,v in ab.items():q("insert or replace into about values(?,?)",(k,v))
db.commit();print(q("pragma quick_check").fetchone(),q("pragma foreign_key_check").fetchall())

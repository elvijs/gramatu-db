"""Make the public copy of a built database: leave out book summaries, apply corrections, add licence notes, zip it.
Usage: python3 build/make_release.py gramatu_db.sqlite dist/gramatu_db.sqlite
The input is not changed. Why summaries are left out: see SOURCES.md."""
import hashlib,pathlib,shutil,sqlite3,subprocess,sys,zipfile
src,out=map(pathlib.Path,sys.argv[1:3])
if src.resolve()==out.resolve():sys.exit('output must be a different file')
out.parent.mkdir(parents=True,exist_ok=True);shutil.copy(src,out)
subprocess.run([sys.executable,str(pathlib.Path(__file__).with_name('apply_corrections.py')),str(out)],check=True)
db=sqlite3.connect(out);q=db.execute
# Catalogues whose reuse terms are confirmed in SOURCES.md. Anything else stops the release.
CLEARED={'Estonian National Bibliography','VD16/VD17/VD18 (German national bibliography of early prints)'}
LNB={'LV (NBA)','LV (LNC)','letika (NBA)','letika (LNC)'}
found={r[0] for r in q('select distinct source_file from books')}-LNB|{r[0] for r in q('select distinct catalogue from external_records')}
if found-CLEARED:
  db.close();out.unlink();sys.exit(f'not released: reuse terms not confirmed for {sorted(found-CLEARED)}. Build without them, or confirm the terms and add them to SOURCES.md and CLEARED')
n=q("delete from notes where field='520'").rowcount
for k,v in {'licence':'CC BY 4.0 for the database as a whole. The parts from the National Library of Latvia and VD16/VD17/VD18 are CC0. Full terms and credits: SOURCES.md in the repository',
            'summaries left out':'Book summaries (MARC field 520) are not in the public copy, because many read like publishers\' own texts. They remain in the National Library of Latvia files'}.items():
  q('insert or replace into about values(?,?)',(k,v))
db.commit();q('VACUUM')
assert q('pragma quick_check').fetchone()[0]=='ok' and not q("select 1 from notes where field='520' limit 1").fetchone()
books=q('select count(*) from books').fetchone()[0];db.close()
z=pathlib.Path(str(out)+'.zip')
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as f:
  f.write(out,out.name)
  for doc in('SOURCES.md',):f.write(pathlib.Path(__file__).parent.parent/doc,doc)
print(f'{books} books, {n} summaries left out\n{z} {z.stat().st_size/1e6:.0f} MB\nsha256 {hashlib.sha256(z.read_bytes()).hexdigest()}')

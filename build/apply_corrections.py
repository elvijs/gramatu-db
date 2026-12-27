"""Apply the corrections in corrections/*.csv to a built database, in place.
Usage: python3 build/apply_corrections.py gramatu_db.sqlite [corrections_dir]

Row ids change between builds, so a correction names a book by its catalogue record:
lnb:<number>, enb:<number> or vd:<number as in external_records.external_id>.
Nothing is written if any row is wrong; every problem is listed."""
import csv,pathlib,sqlite3,sys
DB=sys.argv[1];DIR=pathlib.Path(sys.argv[2] if len(sys.argv)>2 else pathlib.Path(__file__).parent.parent/'corrections')
COLS=['record','field','old_value','new_value','evidence','contributor']
FIELDS={'title','title_modern','year','language','typeface','spelling','publisher','printer','extent'}
ALLOWED={'typeface':{'gothic','gothic (part)','gothic with some roman','gothic with some cyrillic','roman'},'spelling':{'old','old (part)','mixed','reformed'}}
CAT={'enb':'Estonian National Bibliography','vd':'VD16/VD17/VD18 (German national bibliography of early prints)'}
db=sqlite3.connect(DB);q=db.execute
def book(rec):
  kind,_,num=rec.partition(':')
  if kind=='lnb':rows=q('select id from books where lnb_id=?',(num,)).fetchall()
  elif kind in CAT:rows=q('select book_id from external_records where catalogue=? and external_id=?',(CAT[kind],num)).fetchall()
  else:return None
  return rows[0][0] if len(rows)==1 else None
errors=[];todo=[]
for f in sorted(DIR.glob('*.csv')):
  with open(f,encoding='utf-8',newline='') as fh:
    r=csv.DictReader(fh)
    if r.fieldnames!=COLS:errors.append(f'{f.name}: columns must be {",".join(COLS)}');continue
    for x in r:
      where=f'{f.name} line {r.line_num}'
      if None in x or None in x.values():errors.append(f'{where}: wrong number of columns');continue
      x={k:v.strip() for k,v in x.items()};fld,new=x['field'],x['new_value'];i=book(x['record'])
      bad=[]
      if i is None:bad.append(f'no single book for {x["record"]!r}')
      if fld not in FIELDS:bad.append(f'field {fld!r} cannot be corrected here')
      if fld in ALLOWED and new not in ALLOWED[fld]:bad.append(f'{fld} must be one of {sorted(ALLOWED[fld])}')
      if fld=='year' and not (new.isdigit() and len(new)==4):bad.append('year must be four digits')
      if not new:bad.append('new_value is empty')
      if not x['evidence']:bad.append('evidence is empty')
      if not bad:
        now=q(f'select {fld} from books where id=?',(i,)).fetchone()[0];now='' if now is None else str(now)
        if now==new:print(f'{where}: already {new!r}, nothing to do');continue
        if now!=x['old_value']:bad.append(f'{fld} is now {now!r}, not {x["old_value"]!r}; check it again')
      errors+=[f'{where}: {b}' for b in bad]
      if not bad:todo.append((i,x))
if errors:sys.exit('\n'.join(errors)+f'\n{len(errors)} problem(s); nothing was changed')
q('create table if not exists corrections(book_id INTEGER REFERENCES books(id), record TEXT, field TEXT, old_value TEXT, new_value TEXT, evidence TEXT, contributor TEXT)')
for i,x in todo:
  fld=x['field'];new=int(x['new_value']) if fld=='year' else x['new_value']
  sets={fld:new}
  if fld in('typeface','spelling'):sets|={fld+'_basis':'corrected',fld+'_evidence':x['evidence']}
  if fld=='typeface':sets['typeface_estimate']=None
  if fld=='year':sets|={'year_from':new,'year_to':new,'year_basis':'corrected'}
  q('update books set '+','.join(f'{k}=?' for k in sets)+' where id=?',[*sets.values(),i])
  q('insert into corrections values(?,?,?,?,?,?,?)',(i,x['record'],fld,x['old_value'] or None,x['new_value'],x['evidence'],x['contributor'] or None))
db.commit();print(f'{len(todo)} correction(s) applied')

"""Add the Estonian National Bibliography and the German VD16/17/18 metadata to the database built by build.py.
Usage: python3 merge.py base.sqlite out.sqlite enb_books.tsv vd_latvia.parquet"""
import csv,re,sys,json,shutil,sqlite3,unicodedata,collections as C
import pyarrow.parquet as pq
from rapidfuzz import fuzz
from places import res,split,P,label,MAN,UNKNOWN
from spell import spell
csv.field_size_limit(10**9)
base,out,enb,vd=sys.argv[1:]
shutil.copy(base,out);d=sqlite3.connect(out);d.execute('PRAGMA foreign_keys=off');d.execute('PRAGMA legacy_alter_table=on')
sql=d.execute("select sql from sqlite_master where name='books'").fetchone()[0]
d.execute('ALTER TABLE books RENAME TO b_old')
d.execute(sql.replace('lnb_id TEXT UNIQUE NOT NULL','lnb_id TEXT UNIQUE'));d.execute('INSERT INTO books SELECT * FROM b_old');d.execute('DROP TABLE b_old')
d.executescript('''CREATE TABLE external_records(id INTEGER PRIMARY KEY, catalogue TEXT, external_id TEXT, book_id INTEGER REFERENCES books(id),
 link_type TEXT, title_similarity REAL, title TEXT, year INTEGER, place TEXT, publisher TEXT, language TEXT, extent TEXT, typeface TEXT, link TEXT, all_fields TEXT);''')
def nt(s):
  s=(s or'').lower().replace('ß','ss').replace('ѣ','е').replace('і','и').replace('ѳ','ф').replace('ſ','s').replace('w','v')
  q=re.sub(r'\[[^\]]*\]',' ',s);s=q if len(q.strip())>8 else s
  s=re.sub(r'ъ\b','',s);s=''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c))
  return re.sub(r'(.)\1+',r'\1',re.sub(r'[^\w]+',' ',s)).strip()
Y=C.defaultdict(list)
def nums(e):return [int(x) for x in re.findall(r'\d+',e or'') if len(x)<5]
ORD={'erster':1,'erste':1,'erstes':1,'ersten':1,'zweiter':2,'zweyter':2,'zweite':2,'zweyte':2,'zweites':2,'zweytes':2,'zweyten':2,'dritter':3,'dritte':3,'drittes':3,'vierter':4,'vierte':4,'viertes':4,'fünfter':5,'fünfte':5,'pirmā':1,'otrā':2,'trešā':3}
def part(t):
  """volume or part number named in a title, if any"""
  t=(t or'').lower();m=re.search(r'\[(\d+)\]\s*$',t) or re.search(r'(?:^|[ .\[(])(?:bd|t|th|theil|teil|band|lfg|вып|вып.|ч|часть|т|том|jg|osa|daļa|sējums|№|nr)\.? ?(\d+)',t) or re.search(r'\b(\d+)\. ?(?:bd|jg|theil|teil|band|osa|daļa|sējums|lfg|d\.)',t)
  if m:return int(m.group(1))
  m=re.search(r'\b('+'|'.join(ORD)+r')\b[^:.]{0,12}(?:theil|teil|band|stück|sammlung|daļa|jahrgang)',t);return ORD[m.group(1)] if m else None
def add(i,t,y,e):
  if y:Y[y].append((i,nt(t),nums(e),part(t)))
for i,t,y,e in d.execute('select id,title,year,extent from books'):add(i,t,y,e)
def find(T,T0,y,ext):
  """-> (book_id, similarity, accepted?)"""
  pt=part(T);TL=nt(T)[:400];T,T0=TL[:90],nt(T0)[:60];pn=nums(ext);pg=max(pn) if pn else None;best=None
  for dy in(0,-1,1):
    for i,t,en,pp in Y.get(y+dy,()):
      s=fuzz.ratio(T,t[:90])
      if len(T0)>14 and len(t)>=len(T0)-3:s=max(s,fuzz.ratio(T0,t[:len(T0)]))
      if s<70:continue
      p=bool(pg and pg in en);far=bool(pg and en and not p and min(abs(pg-x) for x in en)>max(4,pg*.04))
      bad=bool(pt and pp and pt!=pp)
      if min(len(TL),len(t))>100:bad|=fuzz.ratio(TL[:min(len(TL),len(t))+10],t[:min(len(TL),len(t))+10])<88
      sc=s+(8 if p else 0)-(8 if far else 0)-abs(dy)*6-(20 if bad else 0)
      if best is None or sc>best[0]:best=(sc,s,p,far,dy,i,bad)
  if not best:return None,0,False
  _,s,p,far,dy,i,bad=best
  ok=(s>=95 and not far and len(T)>=8 and (dy==0 or p)) or (p and s>=(80 if pg>=32 else 95) and dy==0) or (p and pg>=48 and s>=72 and dy==0)
  return i,s,ok and not bad
def lvres(s):
  g=res(s);
  return g if g and (P[g]['code'].startswith('PPLC') or P[g]['code'].startswith('PPLA') or s.lower().strip(' .[]') in MAN or P[g]['name'] in('Sloka','Rembate')) else None
nid=d.execute('select max(id) from books').fetchone()[0];eid=0;st=C.Counter();placed=set(r[0] for r in d.execute('select id from places'))
def script(t):
  a=len(re.findall('[\u0400-\u04ff]',t));b=len(re.findall('[A-Za-zĀ-ž]',t));return 'Cyrillic' if a>b else 'Latin' if b else None
def put(cat,xid,title,title0,resp,y,ytxt,lang,langs,pubp,prip,publ,prn,ext,ill,size,edition,series,tf,tfe,link,people,subj,notes,full):
  global nid,eid
  ps=[(s,lvres(s)) for v in pubp for s in split(v)];qs=[(s,lvres(s)) for v in prip for s in split(v)]
  if not any(g for _,g in ps+qs):st[cat,'skipped: no place in Latvia']+=1;return
  i,s,ok=find(title,title0,y,ext) if y else (None,0,False)
  eid+=1
  if ok:
    typ='same book';bid=i;r=d.execute('select typeface,link from books where id=?',(i,)).fetchone()
    if tf:
      if r[0] is None or (r[0]=='roman' and d.execute("select typeface_basis like 'inferred%' from books where id=?",(i,)).fetchone()[0] and tf=='roman'):
        st[cat,'typeface filled on existing book' if r[0] is None else 'inferred roman confirmed']+=1
        d.execute('update books set typeface=?,typeface_basis=?,typeface_evidence=? where id=?',(tf,f'stated by {cat}',tfe,i))
      else:st[cat,'typeface agrees' if r[0].split()[0]==tf else 'typeface disagrees (library value kept)']+=1
    if link and not r[1]:d.execute('update books set link=? where id=?',(link,i));st[cat,'link added']+=1
  else:
    nid+=1;bid=nid;dup=i if s>=85 else None;typ='added as new book' if not dup else 'added as new book, possible duplicate'
    sc=script(title);sp=xb=xe=None
    if lang=='lav' and y:
      z,o,n=spell(title)
      if y>=1946 and z!='old':sp,xb='reformed','inferred from date (1946 or later)'
      elif y<1908:sp,xb='old','inferred from date (before the 1908 reform)' if z!='old' else 'inferred from title'
      elif z in('old','reformed'):sp,xb,xe=z,'inferred from title',f'title words: {o:g} old, {n:g} reformed'
    elif lang=='rus' and y and sc=='Cyrillic' and (y<1918 or y>=1946):sp,xb=('old','inferred from date (before the 1918 reform)') if y<1918 else ('reformed','inferred from date (1946 or later)')
    tb=f'stated by {cat}' if tf else None
    if not tf and sc=='Latin' and y and y>=1946:tf2,tb='roman','inferred from date (1946 or later)'
    else:tf2=tf
    a=next((x for x in ps if x[1]),ps[0] if ps else (None,None));q=next((x for x in qs if x[1]),qs[0] if qs else (None,None))
    for role,l in(('publication',ps),('printing',qs)):
      for k,(t,g) in enumerate(l):
        d.execute('insert into book_places values(?,?,?,?,?)',(bid,role,k,t,g))
    for _,g in ps+qs:
      if g and int(g) not in placed:placed.add(int(g));d.execute('insert into places values(?,?,?,?,?)',(int(g),label(g),P[g]['lat'],P[g]['lon'],P[g]['code']))
    row=dict(id=bid,source_file=cat,title=title,responsibility=resp,edition=edition,series=series,year=y,year_from=y,year_to=y,year_text=ytxt,year_basis=f'stated by {cat}' if y else None,language=lang,languages_all=langs,
      script=sc,script_basis='inferred from title' if sc else None,typeface=tf2,typeface_basis=tb,typeface_evidence=tfe,spelling=sp,spelling_basis=xb,spelling_evidence=xe,
      publication_place=a[0],publication_place_id=a[1],publication_place_basis=f'stated by {cat}'+('; name standardised' if a[1] else '') if a[0] else None,publisher=publ,published_in_latvia=1 if any(g for _,g in ps) else 0 if ps else None,
      printing_place=q[0],printing_place_id=q[1],printing_place_basis=f'stated by {cat}'+('; name standardised' if q[1] else '') if q[0] else None,printer=prn,printed_in_latvia=1 if any(g for _,g in qs) else 0 if qs else None,
      extent=ext,illustrations=ill,size=size,link=link,possible_duplicate_of=dup)
    d.execute(f"insert into books({','.join(row)}) values({','.join('?'*len(row))})",list(row.values()))
    for k,(nm,dt,ro,kd) in enumerate(people):d.execute('insert into contributors values(?,?,?,?,?,?)',(bid,k,nm,dt,ro,kd))
    for x in subj:d.execute('insert into subjects values(?,?,?)',(bid,'topic',x))
    for x in notes:d.execute('insert into notes values(?,?,?)',(bid,cat,x))
    if y:add(bid,title,y,ext)
  st[cat,typ]+=1
  d.execute('insert into external_records values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(eid,cat,xid,bid,typ,round(s,1) if i else None,title,y,'; '.join(x for x,_ in ps) or None,publ,lang,ext,tf,link,json.dumps(full,ensure_ascii=False)))
# ---- Estonian
CAT='Estonian National Bibliography';o=lambda x:x or None
for x in csv.DictReader(open(enb,encoding='utf-8',newline=''),delimiter='\t'):
  if x['publication_place_control'].strip()!='lv' and not re.search(r'Rig|Rīg|Риг|Mitau|Митав|Jelgav|Riia|Miitav|Liba|Liep|Walk|Wolmar|Wenden',x['publication_place']+x['manufacturing_place']):continue
  y=x['publication_date_cleaned'][:4];y=int(y) if y.isdigit() else None
  tf={'f':'gothic','a':'roman'}.get(x['typeface'].strip())
  T=' : '.join(filter(None,[x['title'].strip(),x['title_remainder'].strip()]))
  if x['title_part_nr'].strip():T+='. '+x['title_part_nr'].strip()
  ppl=[(n.strip(),None,r,'person') for f,r in(('creator','aut'),('contributor',None)) for n in x[f].split(';') if n.strip()]
  put(CAT,x['id'],T,x['title'],None,y,o(x['publication_date']),o(x['language']),o('; '.join(filter(None,[x['language'],x['language_additional']]))),[x['publication_place']],[x['manufacturing_place']],o(x['publisher_harmonized'] or x['publisher']),o(x['manufacturer']),f"{x['page_count']} p." if x['page_count'] else None,None,o(x['physical_size']),o(x['edition_statement']),o(x['series_statement']),
   tf,'catalogue typeface code: '+x['typeface'] if tf else None,o(x['access_uri'].split(';')[0].strip()),ppl,[s.strip() for s in x['topic_keyword'].split(';') if s.strip()],[],{k:v for k,v in x.items() if v})
# ---- German
CAT='VD16/VD17/VD18 (German national bibliography of early prints)'
V=pq.read_table(vd).to_pylist();L=lambda v:[] if v is None else v if isinstance(v,list) else [z for z in (re.findall(r"'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"",v) and [a or b for a,b in re.findall(r"'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"",v)])] if v.startswith("['") or v.startswith('["') else [v]
vol={m for r in V for m in re.findall(r'!(\w+)!',str(r['4160 Verknüpfung zur mehrteiligen Monografie (Überordnung)'] or ''))}
g=lambda r,k:next((v for c,v in r.items() if c.startswith(k)),None)
nm=lambda v:re.sub(r'\$P','',re.sub(r'^!\w+!','',v))
for r in V:
  kind=(g(r,'0500')or'')[:2]
  if kind[1:2] in('b','d','v'):st[CAT,'skipped: periodical']+=1;continue
  if kind[1:2]=='c' and g(r,'0100') in vol:st[CAT,'skipped: set whose volumes are listed']+=1;continue
  t=g(r,'4000') if isinstance(g(r,'4000'),str) else ' '.join(L(g(r,'4000')));
  t4=' '.join(L(g(r,'4150')))
  v=re.match(r'#([^#]*)#',str(g(r,'4160') or''));prt_=v.group(1).split('.')[0] if v and v.group(1) else None
  t0,_,resp=(t or t4).partition('$h');t0=t0.replace('@','');resp=resp.split('$')[0] or None
  main_=t0.split('$')[0];full=re.sub(r'\$[a-z]',' : ',t0)
  if t and t4 and kind[1:2] in('f','F'):full=t4.split('$')[0].replace('@','')+'. '+full
  if not t and prt_:full+=f'. [{prt_}]'
  yt=g(r,'1100') or '';y=int(yt[:4]) if yt[:4].isdigit() else None
  pub4030=[x for x in L(g(r,'4030'))];pubs='; '.join(dict.fromkeys(x.split('$n',1)[1].split('$')[0] for x in pub4030 if '$n' in x)) or None
  if pubs and re.search('nicht ermittelbar',pubs):pubs=None
  pl=[(nm(x).split(' ;')[0].split('$')[0],x) for x in L(g(r,'4040'))]
  pu=[a for a,x in pl if '$4mfp' not in x or '$4pup' in x] or [x.split('$n')[0] for x in pub4030];mf=[a for a,x in pl if '$4mfp' in x]
  mf+=[x.split('$n')[0] for x in L(g(r,'4045')) if not mf]
  la=(g(r,'1500')or'')
  ls=re.findall(r'(?:^|\$a)(\w{3})',la if isinstance(la,str) else la[0]);link=None
  for k in('4950','4951','3433'):
    for x in L(g(r,k)):
      m=re.match(r'https?://[^\s$]+',x);link=link or (m.group() if m else None)
  sn=str(g(r,'4221')or'');tf='gothic' if re.search('fraktur',sn,re.I) else None
  ppl=[]
  for k,kd in(('3000','person'),('3001','person'),('3002','person'),('3010','person'),('3050','person'),('3100','organisation'),('3110','organisation'),('4043','printer or publisher')):
    for x in L(g(r,k)):
      n=nm(x);dt=re.search(r'\*([^*]+)\*',n);ro=re.search(r'\$4(\w{3})',n);z=re.split(r'\$[BD4e]| \*| ; ID',n)[0];z=re.sub(r'\$\w',' ',z).strip()
      if z:ppl.append((z,dt.group(1) if dt else None,ro.group(1) if ro else None,kd))
  put(CAT,g(r,'2190') or g(r,'2191') or g(r,'2192') or 'PPN '+g(r,'0100'),full.strip(),main_,resp,y,yt.replace('$n',' ')or None,ls[0] if ls else None,'; '.join(ls)or None,pu,mf,pubs,None,'; '.join(L(g(r,'4060')))or None,'; '.join(L(g(r,'4061')))or None,'; '.join(L(g(r,'4062')))or None,'; '.join(L(g(r,'4020')))or None,None,tf,sn if tf else None,link,ppl,
    [nm(x).split('$')[0].split(' ;')[0] for x in L(g(r,'5570'))],[x for k in('4201','4221') for x in L(g(r,k))],{k:v for k,v in r.items() if v})
for t,c in(('books','year'),('books','language'),('books','typeface'),('books','spelling'),('books','publication_place_id'),('external_records','book_id')):d.execute(f'CREATE INDEX IF NOT EXISTS ix_{t}_{c} ON {t}({c})')
d.executemany('INSERT OR REPLACE INTO about VALUES(?,?)',[('source: Estonian National Bibliography','Curated books dataset, https://zenodo.org/records/22205912, CC BY 4.0. Books published or printed in Latvia'),
 ('source: VD16/VD17/VD18','Staatsbibliothek zu Berlin, VD-Metadata, https://huggingface.co/datasets/SBB/VD-Metadata, CC0, downloaded from K10plus in February 2025. Titles naming a place in Latvia; periodicals left out'),
 ('external_records','One row per Estonian or German record. book_id is the matching or newly added row in books; link_type says which; all_fields keeps the original record'),
 ('matching','Same title (fuzzy), year and page count. Doubtful matches were added as new books with possible_duplicate_of filled in'),
 ('Walk','Walk is now split between Valka (Latvia) and Valga (Estonia); books from Walk are placed in Valka and need checking')])
d.commit();d.execute('VACUUM')
for k in sorted(st):print(k,st[k])
print(d.execute('select count(*) from books').fetchone(),d.execute('pragma quick_check').fetchone())

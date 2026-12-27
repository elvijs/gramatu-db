import json,re,sqlite3,zlib,os,collections as C,html
from spell import *; from places import *; from dates import yr
DB='gramatu_db.sqlite'
if os.path.exists(DB):os.remove(DB)
d=sqlite3.connect(DB);d.executescript('''
CREATE TABLE books(
 id INTEGER PRIMARY KEY, lnb_id TEXT UNIQUE NOT NULL, source_file TEXT NOT NULL,
 title TEXT, title_modern TEXT, responsibility TEXT, original_title TEXT, edition TEXT, series TEXT,
 year INTEGER, year_from INTEGER, year_to INTEGER, year_text TEXT, year_basis TEXT,
 language TEXT, languages_all TEXT, translated_from TEXT,
 script TEXT, script_basis TEXT,
 typeface TEXT, typeface_basis TEXT, typeface_evidence TEXT,
 spelling TEXT, spelling_basis TEXT, spelling_evidence TEXT,
 publication_place TEXT, publication_place_id INTEGER REFERENCES places(id), publication_place_basis TEXT,
 publisher TEXT, published_in_latvia INTEGER,
 printing_place TEXT, printing_place_id INTEGER REFERENCES places(id), printing_place_basis TEXT, printer TEXT, printed_in_latvia INTEGER,
 extent TEXT, illustrations TEXT, size TEXT, isbn TEXT, udc TEXT, genre TEXT, link TEXT,
 possible_duplicate_of INTEGER REFERENCES books(id));
CREATE TABLE places(id INTEGER PRIMARY KEY, name TEXT, latitude REAL, longitude REAL, kind TEXT);
CREATE TABLE book_places(book_id INTEGER REFERENCES books(id), role TEXT, seq INTEGER, as_written TEXT, place_id INTEGER REFERENCES places(id));
CREATE TABLE contributors(book_id INTEGER REFERENCES books(id), seq INTEGER, name TEXT, dates TEXT, role TEXT, kind TEXT);
CREATE TABLE subjects(book_id INTEGER REFERENCES books(id), kind TEXT, term TEXT);
CREATE TABLE notes(book_id INTEGER REFERENCES books(id), field TEXT, note TEXT);
CREATE TABLE about(key TEXT PRIMARY KEY, value TEXT);''')
NEWG=re.compile(r'[^.;"]*(?:gotisk\w+ (?:rakst|burt|druk|šrift)|frakt[uū]r)[^.;"]*',re.I)
OLDN=re.compile(r'[^.;"]*vec\w+ ortogr[^.;"]*',re.I);NEWN=re.compile(r'[^.;"]*jaun\w+ ortogr[^.;"]*',re.I)
CYR=re.compile('[\u0400-\u04ff]');HEB=re.compile('[\u0590-\u05ff]');LAT=re.compile(r'[A-Za-zĀ-ž]')
PRE18=re.compile('[ѣѢіІѳѲѵ]|[бвгджзклмнпрстфхцчшщ]ъ(?![а-яё])',re.I)
def sub(r,t,cs,ind2=None):return [v.strip() for x in r.get(t,[]) if ind2 is None or x[0][1] in ind2 for c,v in x[1:] if c in cs and v.strip()]
def tidy(v):return re.sub(r'\s*[:;,/=]\s*$','',v).strip()
def J(l):return '; '.join(dict.fromkeys(l)) or None
used=set();rows=0;kept=C.Counter()
def places_of(r):
  pub=[];pri=[]
  for x in r.get('264',[]):
    k=x[0][1]
    for c,v in x[1:]:
      if c=='a':(pri if k=='3' else pub if k in'1 ' else []).append(v)
  for x in r.get('260',[]):
    for c,v in x[1:]:
      if c=='a':pub.append(v)
      if c=='e':pri.append(v)
  return pub,pri
SRC=(('40896840','LV (NBA)',1),('40895279','LV (LNC)',1),('41022883','letika (LNC)',0),('40896946','letika (NBA)',0))
bid=0;B=[];BP=[];CO=[];SU=[];NO=[];RA=[]
for f,name,lv in SRC:
  for l in open(f+'.jl',encoding='utf-8'):
    r=json.loads(l);pub,pri=places_of(r)
    ps=[(s,res(s)) for v in pub for s in split(v)];qs=[(s,res(s)) for v in pri for s in split(v)]
    if not lv and not any(g for s,g in qs):continue
    bid+=1;kept[name]+=1
    z=r.get('008')or'';T=title(r);y=yr(r)
    # --- date
    ytxt=J(sub(r,'264','c','1 ')+sub(r,'260','c'));y1=y2=y;yb='stated by library' if y else None
    if y and re.search(r'\[|\?|ca|ap\.',ytxt or''):yb='supplied by library (uncertain or not on the book)'
    if not y:
      m=re.match(r'(1[5-9]|20)([\du])u',z[7:11]) or re.search(r'(1[5-9]|20)(\d)-',ytxt or'')
      if m:
        a,b=m.group(1),m.group(2)
        y1,y2=(int(a+'00'),int(a+'99')) if b=='u' else (int(a+b+'0'),int(a+b+'9'));yb='decade or century only'
    # --- language
    la=sub(r,'041','ad');L=z[35:38].strip() or (la[0] if la else None);nb=' '.join(sub(r,'500','a')+sub(r,'546','a'))
    ltg=('ltg' in la and (la[0]=='ltg' or L!='lav')) or (la[:1]==['ltg']) or bool(re.search(r'teksts latgaliešu rakstu valod',nb,re.I))
    if ltg:L='ltg'
    # --- script
    ct=clean(T);nc,nl,nh=len(CYR.findall(ct)),len(LAT.findall(ct)),len(HEB.findall(ct))
    sc=None if nc+nl+nh==0 else 'Hebrew' if nh>nl+nc else 'Cyrillic' if nc>nl else 'Latin';sb='inferred from title' if sc else None
    if L in('heb','yid') and sc=='Latin':sc='Hebrew';sb='inferred from language (title is transliterated)'
    # --- typeface
    n5=' '.join(sub(r,'500','a')+sub(r,'546','a'));m=NEWG.search(n5);tf=tb=te=None
    if m:
      te=m.group().strip();tb='stated by library';tl=te.lower()
      if re.search(r'daļ|valodas teksts|vietām|valod\w+ -',tl) and not re.search(r'švāb',tl):tf='gothic (part)'
      elif re.search(r'antīkv|antikv|latīņu burt|krievu burt',n5.lower()):tf='gothic with some roman'if not re.search('krievu burt',n5.lower()) else 'gothic with some cyrillic'
      else:tf='gothic'
    elif sc=='Latin' and y and y>=1946:tf='roman';tb='inferred from date (1946 or later)'
    elif sc=='Latin' and ltg:tf='roman';tb='inferred from language (Latgalian was set in roman type)'
    # --- spelling
    sp=xb=xe=None;m=OLDN.search(n5);m2=NEWN.search(n5)
    if m and re.search('vecslāv',m.group(),re.I):m=None
    if m:
      xe=m.group().strip();xb='stated by library';sp='old (part)' if re.search(r'daļ|valodas teksts',xe,re.I) else 'old'
    elif L=='lav':
      s,o,n=spell(T);ev=f'title words: {o:g} old, {n:g} reformed'
      if s=='old' and (not y or y<1946):sp,xb,xe='old','inferred from title',ev
      elif s=='mixed' and (not y or 1900<=y<1946):sp,xb,xe='mixed','inferred from title',ev
      elif y and y<1908:sp,xb='old','inferred from date (before the 1908 reform)'
      elif s=='reformed' and y and y>=1908 and y<1946:sp,xb,xe='reformed','inferred from title',ev
      elif y and y>=1946 and s!='old':sp,xb='reformed','inferred from date (1946 or later)'
    elif L=='rus' and sc=='Cyrillic':
      if PRE18.search(ct):sp,xb,xe='old','inferred from title','pre-1918 Russian letters'
      elif y and y<1918:sp,xb='old','inferred from date (before the 1918 reform)'
      elif y and y>=1946:sp,xb='reformed','inferred from date (1946 or later)'
    if y and y>=1946 and tf=='roman' and ((sp or '').startswith('old') or (L=='lav' and sp is None)):tf=tb=None
    # --- places
    def main(l):
      g=next((x for x in l if x[1]),None);return g or (l[0] if l else (None,None))
    a,ag=main(ps);q,qg=main(qs)
    if a and UNKNOWN.search(a):a=None
    def basis(raws,g):
      if not raws:return None
      return ('supplied by library' if raws[0].lstrip().startswith('[') else 'stated by library')+('; name standardised' if g else '')
    pinlv=1 if any(g for s,g in qs) else (0 if qs else None)
    for role,L2 in(('publication',ps),('printing',qs)):
      for i,(s,g) in enumerate(L2):
        BP.append((bid,role,i,s,g));
        if g:used.add(g)
    pubs=J([tidy(v) for v in sub(r,'264','b','1 ')+sub(r,'260','b')]);prt=J([tidy(v).strip('()') for v in sub(r,'264','b','3')+sub(r,'260','f')])
    mod=re.findall(r'\[([^\]]{4,})\]',T) if sp and sp.startswith('old') else []
    isb=J([re.sub(r'[^\dXx]','',v) for v in sub(r,'020','a')])
    B.append((bid,r['001'],name,tidy(T),J(mod),J(sub(r,'245','c')),J([tidy(v) for v in sub(r,'240','a')]),J(sub(r,'250','a')),J([tidy(v) for v in sub(r,'490','a')]),
      y,y1,y2,ytxt,yb,L,J(la),J(sub(r,'041','h')),sc,sb,tf,tb,te,sp,xb,xe,
      a,ag,basis(pub,ag) if a else None,pubs,(0 if y and y<1588 and 'starp' not in (ytxt or '') else 1) if lv else 0,q,qg,basis(pri,qg) if q else None,prt,pinlv,
      J([tidy(v) for v in sub(r,'300','a')]),J([tidy(v) for v in sub(r,'300','b')]),J(sub(r,'300','c')),isb,J(sub(r,'080','a')+sub(r,'081','a')),J(sub(r,'655','a')),next(iter(sub(r,'856','u')),None),None))
    i=0
    for t,k in(('100','person'),('110','organisation'),('700','person'),('710','organisation'),('720','name as written')):
      for x in r.get(t,[]):
        g=lambda c:[v.strip() for cc,v in x[1:] if cc==c]
        if g('a'):CO.append((bid,i,' '.join(tidy(v) for v in g('a')+g('b')),J(tidy(v) for v in g('d')),J(tidy(v) for v in g('4')+g('e')) or('aut' if t=='100' else None),k));i+=1
    for t,k in(('600','person'),('610','organisation'),('650','topic'),('651','place'),('655','genre')):
      for x in r.get(t,[]):
        s=' -- '.join(tidy(v) for c,v in x[1:] if c in'avxyz')
        if s:SU.append((bid,k,s))
    for t in('500','504','505','510','520','534','546','561','563','590'):
      for x in r.get(t,[]):
        s=' '.join(v for c,v in x[1:] if c not in'0125')
        if s:NO.append((bid,t,s))
d.executemany('INSERT INTO places VALUES(?,?,?,?,?)',[(int(g),label(g),P[g]['lat'],P[g]['lon'],P[g]['code']) for g in used])
d.executemany('INSERT INTO books VALUES('+','.join('?'*len(B[0]))+')',B)
for t,L_ in(('book_places',BP),('contributors',CO),('subjects',SU),('notes',NO)):
  d.executemany(f'INSERT INTO {t} VALUES('+','.join('?'*len(L_[0]))+')',L_)
# possible duplicates: same normalised title, year, main place, volume text and extent start
seen={};dup=[]
for b in B:
  k=(re.sub(r'\W+','',(b[3]or'').lower()),b[9],b[26])
  pg=re.search(r'\d+',b[35] or'');k+=(pg.group() if pg else None,b[7])
  if len(k[0])>8 and b[9]:
    if k in seen:dup.append((seen[k],b[0]))
    else:seen[k]=b[0]
d.executemany('UPDATE books SET possible_duplicate_of=? WHERE id=?',dup)
for t,c in(('books','year'),('books','language'),('books','typeface'),('books','spelling'),('books','publication_place_id'),('contributors','book_id'),('contributors','name'),('subjects','book_id'),('notes','book_id'),('book_places','book_id')):
  d.execute(f'CREATE INDEX ix_{t}_{c} ON {t}({c})')
d.executemany('INSERT INTO about VALUES(?,?)',[
 ('source','National Library of Latvia retrospective bibliography, books 2025 set, https://dom.lndb.lv/data/obj/1655471.html, extracted February 2026, CC0'),
 ('place coordinates','GeoNames (geonames.org), CC BY 4.0'),
 ('inclusion','All records from the two files for books published in Latvia, plus records from the two "letika" files (published abroad) whose printing place is in Latvia'),
 ('published_in_latvia','Follows the library file the record came from, except that books before 1588 are 0, because the first press in Riga opened that year'),
 ('basis columns','"stated" and "supplied" come from the library record; "inferred" was worked out by rule and can be wrong'),
 ('empty typeface','Unknown, not roman: the library notes Gothic type but does not always do so, and rarely notes roman'),
 ('spelling','old / reformed refers to the 1908 Latvian reform or the 1918 Russian reform; not assessed for other languages, including Latgalian'),
 ('possible_duplicate_of','Same title, year, place, edition and page count as an earlier row; nothing has been removed')])
d.commit();d.execute('VACUUM');d.close();print(bid,kept,len(dup),os.path.getsize(DB)/1e6)

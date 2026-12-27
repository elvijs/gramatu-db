import re,csv,collections as C
P={}
for l in open('geo_LV.txt',encoding='utf-8'):
  f=l.rstrip('\n').split('\t');P[f[0]]=dict(name=f[1],cls=f[6],code=f[7],lat=float(f[4]),lon=float(f[5]),pop=int(f[14] or 0))
lvname={}
N=C.defaultdict(set)
for g,p in P.items():N[p['name'].lower()].add(g)
for l in open('geo_LV_alt.txt',encoding='utf-8'):
  f=l.rstrip('\n').split('\t')
  if f[1] in P and f[2] not in('link','post','wkdt','iata','icao','unlc'):
    N[f[3].lower()].add(f[1])
    if f[2]=='lv' and (f[1] not in lvname or f[4]=='1'):lvname[f[1]]=f[3]
def rank(g):
  p=P[g];return (p['cls']=='P',p['code'].startswith('PPLC') or p['code'].startswith('PPLA'),p['pop'],p['cls']=='A',-int(g))
NM={n:max(s,key=rank) for n,s in N.items() if any(P[g]['cls'] in'PA' for g in s)}
MAN={'rihga':'Rīga','rihgâ':'Rīga','rihgā':'Rīga','rīgā':'Rīga','rigae':'Rīga','riga':'Rīga','rigā':'Rīga','rigâ':'Rīga','rîgâ':'Rīga','rihge':'Rīga','rigê':'Rīga','ригa':'Rīga','р.':'Rīga','р':'Rīga','rige':'Rīga','rygoje':'Rīga','dinaminde':'Rīga','rīga āgenskalns':'Rīga','rīga agenskalns':'Rīga','rīga agenskalnos':'Rīga','stučka':'Aizkraukle','стучка':'Aizkraukle','lielvārds':'Lielvārde','alschwanga':'Alsunga','двинскъ':'Daugavpils','aluksnê':'Alūksne','rūjene':'Rūjiena','schloß mitau':'Jelgava','latvija':None,'varšava':None,'ukraina':None,'малпилс':'Mālpils','āgenskalns':'Rīga','bulduri':'Jūrmala','latvia':None,'латвия':None,'lettland':None,'jelgawa':'Jelgava','jelgawâ':'Jelgava','jelgawā':'Jelgava','jelgavā':'Jelgava','mitau':'Jelgava','mitaviae':'Jelgava','mitawa':'Jelgava','mitavia':'Jelgava','митава':'Jelgava','libau':'Liepāja','либава':'Liepāja','leepaja':'Liepāja','leepajâ':'Liepāja','leepajā':'Liepāja','liepājā':'Liepāja','zehsis':'Cēsis','zehsîs':'Cēsis','cēsīs':'Cēsis','wenden':'Cēsis','walmeera':'Valmiera','walmeerâ':'Valmiera','valmierā':'Valmiera','wolmar':'Valmiera','walka':'Valka','walkâ':'Valka','walk':'Valka','valkā':'Valka','wentspils':'Ventspils','windau':'Ventspils','ventspilī':'Ventspils','виндава':'Ventspils','dünaburg':'Daugavpils','dwinska':'Daugavpils','двинск':'Daugavpils','daugavpilī':'Daugavpils','dwinsk':'Daugavpils','rēzeknē':'Rēzekne','rehsekne':'Rēzekne','режица':'Rēzekne','rositten':'Rēzekne','kuldiga':'Kuldīga','kuldigâ':'Kuldīga','goldingen':'Kuldīga','kuldīgā':'Kuldīga','tukumā':'Tukums','tukuma':'Tukums','tukumâ':'Tukums','bauska':'Bauska','bauskā':'Bauska','bauskâ':'Bauska','talsos':'Talsi','talsōs':'Talsi','talsen':'Talsi','jehkabpils':'Jēkabpils','jakobstadt':'Jēkabpils','rujene':'Rūjiena','rūjienā':'Rūjiena','ruhjena':'Rūjiena','limbaschi':'Limbaži','limbažos':'Limbaži','lemsal':'Limbaži','smiltene':'Smiltene','smiltenê':'Smiltene','smiltenē':'Smiltene','aisputê':'Aizpute','aispute':'Aizpute','hasenpoth':'Aizpute','saldū':'Saldus','madonā':'Madona','ludzā':'Ludza','люцин':'Ludza'}
def res(raw):
  s=re.sub(r'[\[\]?!()":]',' ',raw or'');s=re.sub(r'\bet[ck]\.?|\bu\.c\.|и др\.?',' ',s);s=re.sub(r'\s+',' ',s).strip(' .,').lower()
  if not s:return None
  for c in (s,re.split(r'\s*[,/=]| un | und | и |\s-\s| i ',s)[0].strip(' .')):
    if c in MAN:
      if MAN[c] is None:return None
      return NM.get(MAN[c].lower())
    if c in NM:return NM[c]
    for a,b in(('ā','a'),('ē','e'),('ī','is'),('ī','s'),('os','i'),('ās','as'),('ū','us'),('е','а'),('е','')):
      if c.endswith(a) and len(c)>4 and c[:-len(a)]+b in NM:return NM[c[:-len(a)]+b]
  return None
def label(g):return lvname.get(g) or P[g]['name']

FOREIGN=set()
def split(raw):
  """one catalogue place string -> list of single places"""
  raw=re.sub(r'\[=.*?\]','',raw or '')
  return [x for x in (y.strip(' :,.[]()') for y in re.split(r'\s*;\s*|\s+un\s+|\s+und\s+',raw)) if x]
UNKNOWN=re.compile(r'^\W*(b\.? ?v|б\.? ?м|s\.? ?l|bez (izd|viet)|izdošanas vieta nav|vieta nav|place of pub)',re.I)

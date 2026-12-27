import re
OLDM=re.compile(r"w|sch|ee|[ſß]|[aeiouāēīū]h(?=[bcdfgjklmnpqrstvzļņķģŗ]|$)|(?:^|[aeiouāēīūnrl])ds[eiīē]|zz|[àâêîôû]|^us$|^is$|^zilw|^ziti|^zeļ|^pehz")
STRONG=re.compile(r"v|[šžč]|ie|^(?:uz|iz)$|dz|^c[eiēī]")
WEAK=re.compile(r"[āēīū]")
def title(r):return ' '.join(v for x in r.get('245',[]) for c,v in x[1:] if c in 'abnp')
def clean(t):
  t=re.sub(r'\[[^\]]*\]?',' ',t);return re.split(r'\s=\s',t)[0]
def spell(t):
  """old / reformed / mixed / None for a Latvian title, plus the counts behind it"""
  o=n=k=0
  for w in re.findall(r"[^\W\d_]+",clean(t).lower()):
    w=re.sub('tehn','ten',w)
    if re.fullmatch('[ivxlcm]+',w):continue
    a,b=OLDM.search(w),STRONG.search(w)
    if a and not b:o+=1
    elif b and not a:n+=1
    elif a and b:o+=.5;n+=.5
    elif WEAK.search(w):k+=1
  if o+n==0:return ('reformed?' if k else None),o,k
  s=o/(o+n)
  return ('old' if s>=.6 else 'reformed' if s<=.25 else 'mixed'),o,n

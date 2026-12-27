"""Turn a MARCXML file from the National Library of Latvia into one JSON record per line.
Usage: python3 extract.py 40896840.xml 40896840.jl"""
import sys,json
import xml.etree.ElementTree as ET
SKIP={'336','337','338','901','908','910','915','919','990','991'}
src,out=sys.argv[1:]
o=open(out,'w',encoding='utf-8');n=0
ctx=ET.iterparse(src,events=('start','end'));_,root=next(ctx)
for ev,e in ctx:
  if ev!='end' or not e.tag.endswith('record'):continue
  r={'t':[]}
  for f in e:
    t=f.get('tag')
    if t is None:r['L']=f.text;continue
    if t<'010':r[t]=f.text;continue
    r['t'].append(t)
    if t not in SKIP:r.setdefault(t,[]).append([(f.get('ind1')or' ')+(f.get('ind2')or' ')]+[[s.get('code'),s.text or''] for s in f])
  o.write(json.dumps(r,ensure_ascii=False)+'\n');n+=1;root.clear()
print(src,n)

import re
def yr(r):
  y=(r.get('008')or'')[7:11]
  if re.match(r'(1[5-9]|20)\d\d$',y):return int(y)
  for t in('264','260'):
    for x in r.get(t,[]):
      for c,v in x[1:]:
        m=c=='c' and re.search(r'(1[5-9]|20)\d\d',v)
        if m:return int(m.group())

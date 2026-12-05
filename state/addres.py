import json,sys
# stdin: lines "VIEW suffix" where suffix = part after create-image/715WaUq7NnncdkTvfqe0/
n=sys.argv[1];P='https://cdn.openart.ai/openart-ai/production/2026-12/create-image/715WaUq7NnncdkTvfqe0/'
try: d=json.load(open(f'res/{n}.json'))
except: d={}
for l in sys.stdin.read().split('\n'):
  if l.strip(): v,s=l.split(); d[v]=P+s
json.dump(d,open(f'res/{n}.json','w'),indent=0); print(n,len(d))

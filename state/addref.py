import json,sys,urllib.parse
# stdin lines: VIEW uploadId objectname resumableid   (objectname = file part after 715WaUq7NnncdkTvfqe0/)
n=sys.argv[1]; P='openart-uploads/production/2026-12/create-image/715WaUq7NnncdkTvfqe0/'
d={}
for l in sys.stdin.read().split('\n'):
  if not l.strip(): continue
  v,i,o,u=l.split()
  name=P+o
  d[v]={'id':i,'url':'https://cdn.openart.ai/'+name,'sign':'https://storage.googleapis.com/upload/storage/v1/b/cdn.openart.ai/o?name='+urllib.parse.quote(name,safe='')+'&uploadType=resumable&upload_id='+u}
json.dump(d,open(f'refs/{n}.json','w'),indent=0)
print(n,len(d))

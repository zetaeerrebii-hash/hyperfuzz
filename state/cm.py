import json,sys,glob,os
from concepts import VERBS
B='F:\\Il mio Drive\\ZRB CLAUDE\\ZRB_ATELIER\\1 projects\\2021 Un disegno per una lezione\\06_CONTINUAZIONE\\'
L=[]
for a in sys.argv[1:]:
  n=int(a); t=f'{n:02d}_{VERBS[n]}'; fo=f'{n:02d} {VERBS[n]}'
  sub='2 immagini AI\\versione 2' if n<=2 else '2 immagini AI'
  for f in sorted(glob.glob(f'/mnt/user-data/outputs/ai/{t}/*.png')):
    L.append({"stagedPath":f,"devicePath":B+fo+'\\'+sub+'\\'+os.path.basename(f)})
  if n>2:
    for f in sorted(glob.glob(f'/mnt/user-data/outputs/{t}/*.jpg')):
      L.append({"stagedPath":f,"devicePath":B+fo+'\\1 screenshot\\'+os.path.basename(f)})
print(json.dumps(L))

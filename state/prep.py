import sys,os,shutil
from PIL import Image
sys.path.insert(0,'/home/claude/purini'); from concepts import VERBS
V6=['P0_disegno','P0b_frontale_prospettiva','P1_frontale_basso','P2_retro_basso','P3_laterale_basso','A2_assonometria_closeup']
for a in sys.argv[1:]:
  n=int(a); v=VERBS[n]; tag=f'{n:02d}_{v}'
  od=f'/mnt/user-data/outputs/{tag}'; os.makedirs(od,exist_ok=True)
  rd=f'/home/claude/purini-refs/{tag}'; os.makedirs(rd,exist_ok=True)
  for w in V6:
    if n<=2:
      src=f'/mnt/user-data/uploads/1 projects/2021 Un disegno per una lezione/06_CONTINUAZIONE/{n:02d} {v}/1 screenshot/{tag}_{w}.jpg'
      im=Image.open(src).convert('RGB')
    else:
      im=Image.open(f'out/{n:02d}/{w}.png').convert('RGB')
    im.save(f'{od}/{tag}_{w}.jpg',quality=93)
    r=im.copy(); r.thumbnail((1024,1024)); r.save(f'{rd}/{tag}_{w}.jpg',quality=90)
  print(tag, [os.path.getsize(f'{rd}/{tag}_{w}.jpg') for w in V6])

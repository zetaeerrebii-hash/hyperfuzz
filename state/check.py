import sys,os
from PIL import Image, ImageDraw
from concepts import VERBS
V6=['P0_disegno','P0b_frontale_prospettiva','P1_frontale_basso','P2_retro_basso','P3_laterale_basso','A2_assonometria_closeup']
RO=['hero','hero_b','frontale_basso','retro_basso','laterale_basso','closeup_alto']
ns=[int(a) for a in sys.argv[2:]]; W=200
sh=Image.new('RGB',(W*6,W*2*len(ns)),'white'); d=ImageDraw.Draw(sh)
for r,n in enumerate(ns):
  t=f'{n:02d}_{VERBS[n]}'; tv=t+('_v2' if n<=2 else '')
  for c,(v,ro) in enumerate(zip(V6,RO)):
    a=Image.open(f'/mnt/user-data/outputs/{t}/{t}_{v}.jpg').convert('RGB'); a.thumbnail((W-2,W-2))
    p=f'/mnt/user-data/uploads/Downloads/{tv}_{ro}.png'
    b=Image.open(p).convert('RGB'); 
    os.makedirs(f'/mnt/user-data/outputs/ai/{t}',exist_ok=True)
    b.save(f'/mnt/user-data/outputs/ai/{t}/{tv}_{ro}.png') if not os.path.exists(f'/mnt/user-data/outputs/ai/{t}/{tv}_{ro}.png') else None
    os.makedirs(f'/home/claude/purini/thumbs/{n:02d}',exist_ok=True)
    tb=b.copy(); tb.thumbnail((720,720)); tb.save(f'/home/claude/purini/thumbs/{n:02d}/{ro}.jpg',quality=86)
    b.thumbnail((W-2,W-2))
    sh.paste(a,(c*W,2*r*W)); sh.paste(b,(c*W,(2*r+1)*W)); d.text((c*W+3,2*r*W+3),f'{n:02d} {ro}',fill='red')
sh.save(sys.argv[1],quality=78)

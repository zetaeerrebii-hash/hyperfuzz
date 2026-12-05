import json,sys,subprocess
from concepts import VERBS
ROLE={'P0_disegno':'hero','P0b_frontale_prospettiva':'hero_b','P1_frontale_basso':'frontale_basso','P2_retro_basso':'retro_basso','P3_laterale_basso':'laterale_basso','A2_assonometria_closeup':'closeup_alto'}
R='/home/claude/purini-refs'; L=[]
for a in sys.argv[1:]:
  n=int(a); tag=f'{n:02d}_{VERBS[n]}'+('_v2' if n<=2 else '')
  for v,u in json.load(open(f'res/{n:02d}.json')).items(): L.append([u,f'{tag}_{ROLE[v]}.png'])
name='dl_'+'_'.join(sys.argv[1:])
json.dump(L,open(f'{R}/jobs/{name}.json','w'))
subprocess.run(['git','-C',R,'add','-A'],check=True)
subprocess.run(['git','-C',R,'commit','-qm',f'{name}\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_0128XcQDpwUKvpdruCnNS3pE'],check=True)
subprocess.run(['git','-C',R,'push','-q','origin','purini-refs'],check=True)
sha=subprocess.check_output(['git','-C',R,'rev-parse','HEAD']).decode().strip()
print(f'https://raw.githubusercontent.com/zetaeerrebii-hash/hyperfuzz/{sha}/jobs/{name}.json')

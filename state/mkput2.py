import json,sys,subprocess
from concepts import VERBS
R='/home/claude/purini-refs'
sha=subprocess.check_output(['git','-C',R,'rev-parse','HEAD']).decode().strip()
L=[]
for a in sys.argv[1:]:
  n=int(a); tag=f'{n:02d}_{VERBS[n]}'
  for k,v in json.load(open(f'refs/{n:02d}.json')).items():
    L.append([f'https://raw.githubusercontent.com/zetaeerrebii-hash/hyperfuzz/{sha}/{tag}/{tag}_{k}.jpg',v['sign']])
name='_'.join(sys.argv[1:])
json.dump(L,open(f'{R}/jobs/{name}.json','w'))
subprocess.run(['git','-C',R,'add','-A'],check=True)
subprocess.run(['git','-C',R,'commit','-qm',f'jobs {name}\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_0128XcQDpwUKvpdruCnNS3pE'],check=True)
subprocess.run(['git','-C',R,'push','-q','origin','purini-refs'],check=True)
sha2=subprocess.check_output(['git','-C',R,'rev-parse','HEAD']).decode().strip()
print(f'https://raw.githubusercontent.com/zetaeerrebii-hash/hyperfuzz/{sha2}/jobs/{name}.json')

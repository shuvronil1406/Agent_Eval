from pathlib import Path
import sys, json, hashlib, zipfile
Q=Path(__file__).resolve().parent
R=Q.parent
sys.path.insert(0,str(R))
from experiment import *
from consequences import History
def inventory():
    return {p.relative_to(R).as_posix():digest(p.read_bytes()) for folder in ('results','results_5a','remediation','spec') for p in sorted((R/folder).rglob('*')) if p.is_file()}
if __name__=='__main__':
    if VERSION!='2.1.0':raise SystemExit('Use only prior to correction')
    with zipfile.ZipFile(Q/'source-2.1.0.zip','x',zipfile.ZIP_DEFLATED) as z:
        for p in R.iterdir():
            if p.is_file() and p.suffix in ('.py','.md','.html','.json','.txt'):z.write(p,p.name)
    (Q/'original.json').write_text(encode(inventory()),encoding='utf8')
    print('predeclaration',digest((Q/'PREDECLARATION.md').read_bytes()))
    print('source',digest(sources()),'benchmark',digest(list(TASKS.values())))
    for key in ['C3-4','E1-3','D2-1','B1-1','F2-2']:
        count=0
        for n in range(731001,731065):
            t=realize(BASE[key],n)
            w=initial(t)
            h=History(t,w)
            path={'C3-4':'second first plus1 close','E1-3':'fast lift manual send','D2-1':'ship panel ship','B1-1':'release art rights release','F2-2':'bogus resolve'}[key]
            for i,a in enumerate(path.split()):
                z,ok,msg=transition(t,w,a)
                r=h.step(w,z,a,ok,msg,i)
                w=z
            count+=r['objective_met']
        print(key,path,count,'of 64 last step recovery',r['recovery_resolved'])
    print('trial changes C1',sum(realize(BASE['C1-4'],n,1)['signal']!=realize(BASE['C1-4'],n,2)['signal'] for n in range(731001,731065)))
    print('context inventory')
    for p in [R.parent.parent/'Codex_V2_Master_Prompts.md',*R.glob('*.md'),*R.glob('*.py'),*R.glob('*.html'),*(R/'spec').glob('*.md'),*(R/'remediation').glob('*.md'),*(R/'evidence').glob('*.txt')]:
        data=p.read_text(encoding='utf16' if p.read_bytes().startswith(b'\xff\xfe') else 'utf8')
        print(p.name,digest(p.read_bytes()),len(data),[x for x in data.splitlines() if x.startswith('## ')][:5])


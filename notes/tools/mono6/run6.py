"""Six-input family, stages 1 and 2: engine, bound tables (table and its dual), root checks.
usage: run6.py <unit number>   (needs the desk skeleton in lean/PEqualNP/Outside/)"""
import sys, os, re, json, subprocess, time
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,G); sys.path.insert(0,os.path.join(G,'..','gen'))
import mk6
from tables6 import info
unit=sys.argv[1]; t0=time.time()
LP=open(G+'/leanpath.txt').read().strip(); LEAN=open(G+'/leanbin.txt').read().strip()
m=re.search(r'Nat.testBit \((\d+) \* 2 \^ 32 \+ (\d+)\)', mk6.stmt_of(unit)); T=int(m.group(1))*2**32+int(m.group(2))
TD=sum(1<<x for x in range(64) if not (T>>(63-x))&1)
f,mins,maxz=info(T); print('unit',unit,'T',T,'minimal true points',[[i for i in range(6) if (x>>i)&1] for x in mins],flush=True)
def sh(c,**k): return subprocess.run(c,shell=True,text=True,capture_output=True,**k)
for D,tab in ((f'{G}/u{unit}',T),(f'{G}/u{unit}d',TD)):
    os.makedirs(D,exist_ok=True)
    if not os.path.exists(f'{D}/Eng{unit}.olean'):
        print(sh(f'python3 {G}/mkeng6.py {unit} {tab} {D}').stdout.strip(),flush=True)
        r=sh(f'LEAN_PATH={D}:{LP} {LEAN} --root=. -o Eng{unit}.olean Eng{unit}.lean',cwd=D)
        if 'error' in r.stdout or not os.path.exists(f'{D}/Eng{unit}.olean'): print('ENGINE FAILED',r.stdout[-400:]); sys.exit(1)
    if not os.path.exists(f'{D}/rt.json'):
        r=sh(f'python3 {G}/oracle6.py {unit} {D}')
        if not os.path.exists(f'{D}/rt.json'): print('ORACLE FAILED',r.stdout[-400:],r.stderr[-300:]); sys.exit(1)
    print(os.path.basename(D),'rt1',json.load(open(f'{D}/rt.json'))['rt1'],round(time.time()-t0),'s',flush=True)
from chunk import run_chunk, masks, MM
D=f'{G}/u{unit}'; rt=json.load(open(D+'/rt.json')); TB=[tuple(e) for e in rt['rt1']+rt['rt2']+rt['rt3']]; FF=2**MM-1
def whole(K,t): return run_chunk(unit,D,TB,K,t,FF,1,6500,300,f'w_{K}_{t}')
def chunks(K,t,n): return [run_chunk(unit,D,TB,K,t,mk,1 if i==0 else 0,6500,300,f'c_{K}_{t}_{n}_{i}') for i,mk in enumerate(masks(n))]
res={}
for K in (9,10):
    res[K]={t: whole(K,t)[0] for t in range(0,K+1)}; print('size',K,'by NOT count:',res[K],flush=True)
c110=[r[0] for r in chunks(11,0,8)]; print('size 11, no NOT, 8 chunks:',c110,flush=True)
c111=chunks(11,1,4); c112=chunks(11,2,2); hi={t: whole(11,t)[0] for t in range(3,12)}
print('size 11, 1 NOT, 4 chunks:',[(r[0],r[1],r[2]) for r in c111],flush=True)
print('size 11, 2 NOT, 2 chunks:',[(r[0],r[1],r[2]) for r in c112],flush=True)
print('size 11, 3+ NOT:',hi,flush=True)
ok10=all(v=='none' for v in res[10].values()); ok11=all(r[0]=='none' for r in c111+c112) and all(v=='none' for v in hi.values())
print('VERDICT:', 'needs a 12-gate AND/OR witness; root checks fit' if ok10 and ok11 and all(x=='none' for x in c110) else 'not the standard 12-gate case, look by hand', round(time.time()-t0),'s',flush=True)

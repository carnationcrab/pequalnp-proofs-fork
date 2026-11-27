# usage: verify.py outfile  -> checks every SOL in file, prints best valid, writes best.codes
import re,sys
from mat import *
FULL=(1<<1024)-1
def inputs():
    w=[]
    for u in range(32): w.append(sum(1<<(u*32+v) for v in range(32)))
    for v in range(32): w.append(sum(1<<(u*32+v) for u in range(32)))
    return w
TARGET=sum(ROWS[u]<<(u*32) for u in range(32))
def check(codes,out):
    w=inputs()
    for o,a,b in codes:
        if a>=len(w) or b>=len(w): return False
        w.append(w[a]&w[b] if o==0 else w[a]|w[b] if o==1 else FULL^w[a])
    return w[out]==TARGET
best=None
for f in sys.argv[1:]:
    for line in open(f):
        if line.startswith("C "):
            m=re.match(r"C (\d+) out (\d+) :",line)
            codes=[tuple(map(int,t)) for t in re.findall(r"\((\d+),(\d+),(\d+)\)",line)]
            n=int(m.group(1)); out=int(m.group(2))
            assert n==len(codes)
            ok=check(codes,out)
            if not ok: print("INVALID",f,n)
            elif best is None or n<best[0]: best=(n,out,codes,f)
if best:
    print("best valid",best[0],"out",best[1],"from",best[3])
    open("best.codes","w").write("%d\n"%best[1]+" ".join("(%d,%d,%d)"%c for c in best[2])+"\n")

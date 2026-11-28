import re, sys, dec
from tables6 import tables
def cutmasks(path):
    s=open(path).read()
    line=re.search(r'^def cutMasks : List ℕ := \[(.*)\]$',s,re.M).group(1)
    # split top-level by "), (" boundaries: entries are parenthesised big expressions separated by ", "
    out=[]; depth=0; cur=''
    for ch in line:
        if ch=='(': depth+=1
        if ch==')': depth-=1
        if ch==',' and depth==0: out.append(cur); cur=''
        else: cur+=ch
    out.append(cur)
    vals=[]
    for e in out:
        v=0
        for w in re.findall(r'0x[0-9a-f]+',e): v=(v<<64)|int(w,16)
        vals.append(v)
    return vals
if __name__=='__main__':
    p=sys.argv[1]; s,big,NN,sx,sy,T=dec.load(p); t=tables(T); cm=cutmasks(p)
    FULL=(1<<NN)-1; P=t['rawP']; AA=t['AA']
    print(len(cm),'masks, bit lengths',[m.bit_length() for m in cm])
    X=[P[v]&FULL for v in range(6)]; Y=[(P[v]>>NN)&FULL for v in range(6)]
    live=AA|((1<<64)-1)   # pair coordinates and the 64 fingerprints
    for i in range(12):
        v=i%6; m=cm[i]
        cands={'X|Y':X[v]|Y[v],'X':X[v],'Y':Y[v],'notX&live':(~X[v])&live&FULL,'notY&live':(~Y[v])&live&FULL,'not(X)&FULL':(~X[v])&FULL,'notY&FULL':(~Y[v])&FULL,
               'notX|notY live':((~X[v])|(~Y[v]))&live&FULL,'notX&notY':(~X[v])&(~Y[v])&FULL,'notX fp + notY pairs':(((~X[v])&((1<<64)-1))|((~Y[v])&AA))&FULL,
               'notX fp + notX pairs':(~X[v])&live&FULL,'notY pairs + notX fp':(((~X[v])&((1<<64)-1))|((~Y[v])&AA))}
        hit=[k for k,c in cands.items() if c==m]
        # also modulo dead coordinates
        hit2=[k for k,c in cands.items() if (c&live)==(m&live)]
        print(i,'var',v,'exact:',hit,'| on live coords:',hit2,'| popcount',bin(m).count('1'),'extra outside live',bin(m&~live).count('1'))

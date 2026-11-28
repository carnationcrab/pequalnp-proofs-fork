# All functions f computed by AND/OR circuits (at most two inputs per gate, missing wire = false,
# empty AND = true) with at most 2n-1 gates that represent equality on the one-hot promise.
# hist[s] = number of such f with exactly s pairs {i<j} where f(1_{i,j}, 0) = true.
import sys, itertools, time
n=int(sys.argv[1]); N=2*n; NI=1<<N; FULL=(1<<NI)-1
var=[sum(1<<a for a in range(NI) if (a>>i)&1) for i in range(N)]   # x_i = bit i, y_j = bit n+j
prom=[(1<<u)|(1<<(n+v)) for u in range(n) for v in range(n)]
PM=sum(1<<a for a in prom); EQ=sum(1<<((1<<u)|(1<<(n+u))) for u in range(n))
base=tuple([0]+var)
G=2*n-1
found=set(); seen=set(); t0=time.time(); cnt=0
def rec(wires, extra, g):
    global cnt
    # wires: tuple of all wire functions; extra: sorted tuple of gate functions
    for f in wires:
        if f&PM==EQ: found.add(f)
    if g==G: return
    cand=set()
    if FULL not in wires: cand.add(FULL)
    L=len(wires)
    for i in range(L):
        a=wires[i]
        for j in range(i+1,L):
            b=wires[j]; cand.add(a&b); cand.add(a|b)
    ws=set(wires)
    if g+1==G:
        for c in cand:
            if c&PM==EQ: found.add(c)
        return
    for c in cand:
        if c in ws: continue
        ne=tuple(sorted(extra+(c,)))
        if ne in seen: continue
        seen.add(ne); cnt+=1
        if g+1==G:
            if c&PM==EQ: found.add(c)
            continue
        rec(wires+(c,), ne, g+1)
rec(base,(),0)
hist={}
for f in found:
    s=0
    for i in range(n):
        for j in range(i+1,n):
            if (f>>((1<<i)|(1<<j)))&1: s+=1
    hist[s]=hist.get(s,0)+1
print('n',n,'states',cnt,'functions',len(found),'hist',sorted(hist.items()),round(time.time()-t0,1))

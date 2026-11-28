import re,json,collections
src=open('K7_DIR/L_19358.lean').read()
i=src.index('def codes'); j=src.index('def circuit')
codes=[(a=='true',int(b),int(c)) for a,b,c in re.findall(r'\((true|false),(\d+),(\d+)\)',src[i:j])]
out=int(re.search(r'codes.map asGate, (\d+)',src).group(1))
rows=json.load(open('K7_DIR/rows.json'))
N=256
print('gates',len(codes),'out',out,'ors',sum(1 for c in codes if c[0]),'ands',sum(1 for c in codes if not c[0]))
# symbolic: OR-only wires as frozenset of vars
val={v:frozenset([v]) for v in range(N)}
kind={v:'or' for v in range(N)}
terms=[]
for g,(isor,a,b) in enumerate(codes):
    w=N+g
    if isor and kind.get(a)=='or' and kind.get(b)=='or':
        val[w]=val[a]|val[b]; kind[w]='or'
    elif not isor and kind.get(a)=='or' and kind.get(b)=='or':
        kind[w]='term'; terms.append((val[a],val[b]))
    else: kind[w]='top'
print('terms',len(terms))
# check input convention: rows first?
def split(s): return sorted(x for x in s if x<128), sorted(x-128 for x in s if x>=128)
T=[]
for P,Q in terms:
    T.append((split(P),split(Q)))
import statistics
print('sizes rowsP,colsP,rowsQ,colsQ:',[ (len(p[0]),len(p[1]),len(q[0]),len(q[1])) for p,q in T][:12])
# verify cover under the guess rows = inputs 0..127
M=[[0]*128 for _ in range(128)]
for (pr,pc),(qr,qc) in T:
    for u in range(128):
        for v in range(128):
            if ((u in pr) or (v in pc)) and ((u in qr) or (v in qc)): M[u][v]=1
ok=all(M[u][v]==((rows[u]>>v)&1) for u in range(128) for v in range(128))
print('cover equals matrix (rows=inputs 0..127):',ok)
json.dump(T,open('K7_DIR/terms1500.json','w'))
for (pr,pc),(qr,qc) in T[:8]: print(pr,pc,'|',qr,qc)

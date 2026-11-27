from mat import *
pc=lambda x:bin(x).count("1")
ints={(1<<N)-1}
for u in range(N):
    ints|={c&ROWS[u] for c in ints}
def rows_of(c): return sum(1<<u for u in range(N) if ROWS[u]&c==c)
conc=[(rows_of(c),c) for c in ints if c]
conc=[(r,c) for r,c in conc if r]
print(len(conc))
unc=list(ROWS)
cover=[]
while any(unc):
    best=max(conc,key=lambda rc:(sum(pc(unc[u]&rc[1]) for u in range(N) if rc[0]>>u&1), -pc(rc[0])-pc(rc[1])))
    g=sum(pc(unc[u]&best[1]) for u in range(N) if best[0]>>u&1)
    cover.append((best,g))
    for u in range(N):
        if best[0]>>u&1: unc[u]&=~best[1]
print("greedy rect cover:",len(cover))
print([(pc(r),pc(c),g) for (r,c),g in cover])
print("incidences",sum(pc(r)+pc(c) for (r,c),g in cover))

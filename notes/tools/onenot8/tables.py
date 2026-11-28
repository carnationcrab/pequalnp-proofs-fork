import re
def big_expr(v):
    words=[]
    if v==0: words=[0]
    while v>0:
        words.append(v & (2**64-1)); v>>=64
    words=words[::-1]
    e='0x%x'%words[0]
    for w in words[1:]:
        e='Nat.lor (Nat.shiftLeft (%s) 64) 0x%x'%(e,w)
    return e
def tables(E, fp):
    def f(x): return any((x>>a)&1 and (x>>b)&1 for a,b in E)
    ind=[y for y in range(256) if not f(y)]
    mis=[y for y in ind if all(f(y|(1<<v)) for v in range(8) if not (y>>v)&1)]
    pairs=set()
    for x in range(256):
        if not f(x): continue
        for v in range(8):
            if (x>>v)&1 and not f(x&~(1<<v)): pairs.add((x,x&~(1<<v)))
    for a,b in E:
        x=(1<<a)|(1<<b)
        pairs.add((x,0))
        for y in mis: pairs.add((x,y))
    coords=[(x,None) for x in fp]   # (X,Y) ; Y None => fingerprint
    segsX=[];segsY=[];dead=[]
    p1=sorted(pairs)
    prev=len(coords)-1
    i=0
    while i<len(p1):
        j=i
        while j<len(p1) and p1[j][0]==p1[i][0]: j+=1
        coords+=p1[i:j]
        coords.append('sepX'); segsX.append((prev,len(coords)-1)); prev=len(coords)-1
        i=j
    p2=sorted(pairs,key=lambda t:(t[1],t[0]))
    i=0
    while i<len(p2):
        j=i
        while j<len(p2) and p2[j][1]==p2[i][1]: j+=1
        coords+=p2[i:j]
        coords.append('sepY'); segsY.append((prev,len(coords)-1)); prev=len(coords)-1
        i=j
    NN=len(coords)
    AA=HX=HY=TG=0
    rawP=[0]*8
    for i,c in enumerate(coords):
        if c=='sepX': HX|=1<<i; continue
        if c=='sepY': HY|=1<<i; continue
        x,y=c
        if y is None:
            if f(x): TG|=1<<i
            yy=0
        else:
            AA|=1<<i; TG|=1<<i; yy=y
        for v in range(8):
            if (x>>v)&1: rawP[v]|=1<<i
            if (yy>>v)&1: rawP[v]|=1<<(NN+i)
    return dict(NN=NN,AA=AA,HX=HX,HY=HY,rawP=rawP,TG=TG,segsX=segsX,segsY=segsY,npairs=len(pairs),mis=mis)

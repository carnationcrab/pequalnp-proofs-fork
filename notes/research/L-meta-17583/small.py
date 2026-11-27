import orc, time, sys
tests={
 "triangle":(3,[(0,1),(1,2),(0,2)]),
 "C5":(5,[(i,(i+1)%5) for i in range(5)]),
 "bowtie":(5,[(0,1),(0,2),(1,2),(2,3),(2,4),(3,4)]),
 "tri+pend3":(6,[(0,1),(1,2),(0,2),(0,3),(1,4),(2,5)]),
 "C6":(6,[(i,(i+1)%6) for i in range(6)]),
 "tri-tri path":(6,[(0,1),(1,2),(0,2),(2,3),(3,4),(4,5),(3,5)]),
 "C7":(7,[(i,(i+1)%7) for i in range(7)]),
 "petersen-ish tri":(7,[(0,1),(1,2),(0,2),(2,3),(3,4),(4,5),(5,6),(6,0)]),
}
for name,(n,E) in tests.items():
    rows=list(range(1<<n))
    for N in range(1,len(E)):
        t0=time.time(); r=orc.search(E,n,N,rows)
        if r is not None:
            ok=all(orc.evalc(n,r[0],r[1],t)==orc.f(E,t) for t in rows)
            print(name,"edges",len(E),"min OR-gates",N,"(|E|-1 = %d)"%(len(E)-1),"valid",ok,r if N<len(E)-1 else "","%.1fs"%(time.time()-t0),flush=True); break
        if time.time()-t0>120: print(name,"N",N,"slow; stop",flush=True); break
    else: print(name,"edges",len(E),"none below",len(E),flush=True)

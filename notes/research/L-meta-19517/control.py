# Positive control for cases.synth3: plant a random circuit in normal form, ask the search to find one.
import sys, random, time, search as cases
def ev(circ, read):
    w=[[ (cases.ROWS[r]>>j)&1 for r in range(25)] for j in range(10)]
    for op,a,b in circ:
        if op=='not': w.append([1-x for x in w[a]])
        elif op=='and': w.append([x&y for x,y in zip(w[a],w[b])])
        else: w.append([x|y for x,y in zip(w[a],w[b])])
    return w
def plant(rnd, read, s, t):
    tries=0
    while True:
        tries+=1
        kinds=['not']*t+['bin']*(s-t); rnd.shuffle(kinds); circ=[]; ok=True; unused=list(read)
        for g,kd in enumerate(kinds):
            avail=read+[10+h for h in range(g)]
            def pick(excl=None):
                # prefer wires not used yet, so that everything ends up used
                pool=[x for x in unused if x!=excl] if (unused and rnd.random()<0.85) else [x for x in avail if x!=excl]
                if not pool: pool=[x for x in avail if x!=excl]
                return rnd.choice(pool)
            if kd=='not':
                a=pick()
                if a>=10 and circ[a-10][0]=='not': ok=False; break
                circ.append(('not',a,a)); used=[a]
            else:
                a=pick(); b=pick(a); circ.append((rnd.choice(['and','or']),a,b)); used=[a,b]
            for x in used:
                if x in unused: unused.remove(x)
            unused.append(10+g)
        if not ok or unused!=[10+s-1]: continue
        w=ev(circ,read)
        ws=[tuple(w[i]) for i in read+[10+h for h in range(s)]]
        if len(set(ws))<len(ws) or any(sum(x) in (0,25) for x in ws): continue
        return circ, w[-1]
for seed in range(int(sys.argv[1])):
    rnd=random.Random(seed); k=rnd.choice([7,8,9]); read=sorted(rnd.sample(range(10),k)); s=rnd.choice([8,9]); t=rnd.choice([1,2])
    circ,tgt=plant(rnd,read,s,t); cases.TGT=tgt; t0=time.time()
    got=cases.synth3(read,s,t)
    good = got is not None and ev([tuple(x) for x in got],read)[-1]==tgt
    print('seed',seed,'k',k,'s',s,'t',t,'found' if got else 'MISSED','correct' if good else 'WRONG',round(time.time()-t0,1),flush=True)

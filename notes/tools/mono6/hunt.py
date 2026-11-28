# Witness hunting: find a pair (i, j) such that 11 more gates suffice when x_i OR x_j is free.
# Uses the base tables (fast; a "no" may be wrong, a "yes" is confirmed later by the SAT witness).
import sys, json, eprobe
unit=sys.argv[1]; D=sys.argv[2]; K=int(sys.argv[3]); base=[tuple(p) for p in json.loads(sys.argv[4])]; order=json.loads(sys.argv[5])
rt=json.load(open(D+'/rt.json')); T=[tuple(e) for e in rt['rt1']+rt['rt2']+rt['rt3']]
for p in order:
    r=eprobe.probe(unit,D,T,base+[tuple(p)],K,tag='h%d_%d_%d'%(K,p[0],p[1]))
    print('E',base+[tuple(p)],'K',K,r[0],round(sum(x[1] for x in r[1])),'s',flush=True)
    if r[0]=='FOUND': break

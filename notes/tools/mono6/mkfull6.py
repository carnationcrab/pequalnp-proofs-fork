import sys, os, json
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,G)
import mk6, synth6
unit=sys.argv[1]; D=sys.argv[2]; out=sys.argv[3]
meta=json.load(open(D+'/meta.json')); T=meta['T']; rt=json.load(open(D+'/rt.json')); wit=json.load(open(D+'/wit.json'))
plan={tuple([k.split(',')[0],int(k.split(',')[1])]):v for k,v in json.load(open(D+'/plan.json')).items()} if os.path.exists(D+'/plan.json') else None
assert synth6.check(T,[tuple(g) for g in wit]) and all(g[0] in ('and','or') for g in wit)
L=open(G+'/tpl_48222.lean').read().split('\n')
src,t=mk6.full(L,unit,T,rt['rt3'],rt['rt2'],rt['rt1'],len(wit),wit,mk6.stmt_of(unit),plan)
open(out,'w').write(src)
print('wrote',out,len(src),'bytes, witness size',len(wit))

import sys,json; sys.path.insert(0,'GEN_DIR')
import mk
unit=sys.argv[1]; D=sys.argv[2]; out=sys.argv[3]
meta=json.load(open(D+'/meta.json')); rt=json.load(open(D+'/rt.json')); wit=json.load(open(D+'/wit.json'))
E=[tuple(e) for e in meta['E']]
L=mk.load_tpl('SCRATCH/ex_34102.lean')
T=lambda k:[tuple(e) for e in rt[k]]
import os
plan=None
if os.path.exists(D+'/plan.json'):
    plan={(k.split(',')[0],int(k.split(',')[1])):v for k,v in json.load(open(D+'/plan.json')).items()}
txt,t=mk.full(L,unit,E,meta['fp'],T('rt3'),T('rt2'),T('rt1'),len(wit),[tuple(g) for g in wit],meta['stmt'],plan)
open(out,'w').write(txt)
print('wrote',out,len(txt.encode()),'bytes; s =',len(wit))

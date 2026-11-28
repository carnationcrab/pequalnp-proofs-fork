import sys,json,random; sys.path.insert(0,'GEN_DIR')
import mk
unit=sys.argv[1]; D=sys.argv[2]
st=json.load(open('/home/user/pequalnp-proofs/.pnp/L-meta-%s.json'%unit))
stmt=st['gap']['statement']
import re
l=[int(t) for t in re.search(r'\(\[([0-9, ]+)\] : List ℕ\)',stmt).group(1).split(',')]
E=[(l[2*i],l[2*i+1]) for i in range(len(l)//2)]
f=lambda x: any((x>>a)&1 and (x>>b)&1 for a,b in E)
acc=[x for x in range(256) if f(x)]
rnd=random.Random(int(unit)); fp=rnd.sample(acc,64)
L=mk.load_tpl('SCRATCH/ex_34102.lean')
txt,t=mk.eng(L,unit,E,fp)
open(D+'/Eng%s.lean'%unit,'w').write(txt)
json.dump(dict(unit=unit,E=E,fp=fp,stmt=stmt,NN=t['NN'],npairs=t['npairs'],mis=t['mis']),open(D+'/meta.json','w'))
print('E',E,'NN',t['NN'],'pairs',t['npairs'],'mis',len(t['mis']),'acc',len(acc))

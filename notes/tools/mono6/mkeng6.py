import sys, os, json
G=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,G)
import mk6
unit=sys.argv[1]; T=int(sys.argv[2]); D=sys.argv[3]
L=open(G+'/tpl_48222.lean').read().split('\n')
src,t=mk6.eng(L,unit,T)
open(f'{D}/Eng{unit}.lean','w').write(src.replace('namespace PEqualNP.Outside.L_meta_'+unit,'namespace PEqualNP.Outside.L_meta_'+unit,1))
json.dump(dict(T=T,mins=t['mins'],maxz=t['maxz'],NN=t['NN'],npairs=t['npairs']),open(f'{D}/meta.json','w'))
print('NN',t['NN'],'pairs',t['npairs'],'minterms',len(t['mins']),'maxzeros',len(t['maxz']))

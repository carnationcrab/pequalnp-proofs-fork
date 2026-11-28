# Quick pre-check for a one-NOT unit: is there an AND/OR witness of the sum-of-products shape with at most 15 gates?
# prints "SOP15 yes <s>" or "SOP15 no".  Needs .pnp/L-meta-<unit>.json.
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sop import sop
unit=sys.argv[1]
stmt=json.load(open('/home/user/pequalnp-proofs/.pnp/L-meta-%s.json'%unit))['gap']['statement']
l=[int(t) for t in re.search(r'\(\[([0-9, ]+)\] : List ℕ\)',stmt).group(1).split(',')]
E=[(l[2*i],l[2*i+1]) for i in range(len(l)//2)]
for s in range(10,16):
    for k in range(1,(s+1)//2+1):
        n1=s-(2*k-1)
        if n1<0: continue
        if sop(E,n1,k): print('SOP15 yes',s); sys.exit(0)
print('SOP15 no')

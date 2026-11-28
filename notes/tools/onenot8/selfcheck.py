import sys; sys.path.insert(0,'GEN_DIR')
import mk,re,functools
L=mk.load_tpl('SCRATCH/ex_34102.lean')
src='\n'.join(L)
ev=lambda e: functools.reduce(lambda v,w:(v<<64)|int(w,16), re.findall(r'0x[0-9a-f]+',e),0)
big={int(m.group(1)):ev(m.group(2)) for m in re.finditer(r'^def bigNat_(\d+) : Nat := (.*)$',src,re.M)}
rawP=[big[i] for i in range(3,11)]
fp=[sum(((rawP[v]>>i)&1)<<v for v in range(8)) for i in range(64)]
l=[int(t) for t in re.search(r'theorem onGraphCorrect.*?\(\[([0-9, ]+)\] : List ℕ\)',src,re.S).group(1).split(',')]
E=[(l[2*i],l[2*i+1]) for i in range(len(l)//2)]
g=lambda n: eval(re.search(r'def %s : List \(ℕ × ℕ\) := (\[.*?\])\n'%n,src).group(1))
wit=[(a,int(b),int(c)) for a,b,c in re.findall(r'⟨\.(\w+), \[(\d+), (\d+)\]⟩', re.search(r'def onWit : .*',src).group(0))]
i=[k for k,x in enumerate(L) if x.startswith('theorem onFinal')][0]
stmt=L[i+1][:-len(' := by')]
out,t=mk.full(L,'34102',E,fp,g('rt3'),g('rt2'),g('rt1'),14,wit,stmt)
O=[x for x in out.split('\n') if not x.startswith('--')]
T=[x for x in L if not x.startswith('--')]
d=[(k,a,b) for k,(a,b) in enumerate(zip(T,O)) if a!=b]
print('selfcheck: lines',len(T),len(O),'diffs',len(d))
for k,a,b in d[:5]: print(k+1,'\n  T:',a[:160],'\n  G:',b[:160])

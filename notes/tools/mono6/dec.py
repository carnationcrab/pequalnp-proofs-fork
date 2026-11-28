import re,sys
def load(path):
    s=open(path).read()
    big={}
    for m in re.finditer(r'^def bigNat_(\d+) : Nat := (.*)$',s,re.M):
        v=0
        for w in re.findall(r'0x[0-9a-f]+',m.group(2)): v=(v<<64)|int(w,16)
        big[int(m.group(1))]=v
    NN=int(re.search(r'^def NN : Nat := (\d+)',s,re.M).group(1))
    segsX=eval(re.search(r'^def segsX : List \(ℕ × ℕ\) := (.*)$',s,re.M).group(1))
    segsY=eval(re.search(r'^def segsY : List \(ℕ × ℕ\) := (.*)$',s,re.M).group(1))
    T=re.search(r'Nat.testBit \((\d+) \* 2 \^ 32 \+ (\d+)\)',s); T=int(T.group(1))*2**32+int(T.group(2))
    return s,big,NN,segsX,segsY,T
if __name__=='__main__':
    s,big,NN,segsX,segsY,T=load(sys.argv[1])
    AA,HX,HY=big[0],big[1],big[2]; P=[big[3+i] for i in range(6)]; TG=big[9]
    print('NN',NN,'T',T,'bitlens',AA.bit_length(),HX.bit_length(),HY.bit_length(),[p.bit_length() for p in P],TG.bit_length())
    f=lambda x:(T>>x)&1
    X=[sum(((P[v]>>i)&1)<<v for v in range(6)) for i in range(NN)]
    Y=[sum(((P[v]>>(NN+i))&1)<<v for v in range(6)) for i in range(NN)]
    print('first 63 X',X[:63]); print('first 63 Y',Y[:63])
    print('AA low 63',bin(AA&((1<<63)-1)).count('1'),'TG low bits', [(TG>>i)&1 for i in range(63)]==[f(X[i]) for i in range(63)])
    for (a,b) in segsX[:4]+segsY[:3]:
        print((a,b),[(X[i],Y[i],(AA>>i)&1,(HX>>i)&1,(HY>>i)&1,(TG>>i)&1,(TG>>(NN+i))&1) for i in range(a,b)])
    print('TG bitlen',TG.bit_length(),'popcount AA',bin(AA).count('1'),'HX',bin(HX).count('1'),'HY',bin(HY).count('1'))

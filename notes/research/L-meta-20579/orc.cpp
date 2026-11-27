#include <bits/stdc++.h>
using namespace std;
typedef uint32_t u32; typedef uint64_t u64;
static u64 rs=88172645463325252ULL;
static inline u64 rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline double rnd01(){ return (rnd()>>11)*(1.0/9007199254740992.0); }
const int MAXI=512, MAXS=64;
#include "greedy2.h"
Greedy2 G;
int main(int argc,char**argv){
  u64 sets[64]; int ns=0; unsigned a,b,c,d; FILE*f=fopen(argv[1],"r"); while(fscanf(f,"%x %x %x %x",&a,&b,&c,&d)==4){ sets[ns++]=(u64)a|((u64)b<<32); sets[ns++]=(u64)c|((u64)d<<32);} 
  int n=atoi(argv[2]); G.noise=argc>3?atof(argv[3]):0; map<int,int> h; for(int i=0;i<n;i++) h[G.run(sets,ns,false)]++;
  for(auto&p:h) printf("%d:%d ",p.first,p.second); printf("\n");
}

// SA over covers: A = OR_i (P_i AND Q_i), P_i,Q_i ORs of variables (rows 0..31, cols 32..63).
#include <bits/stdc++.h>
using namespace std;
typedef uint32_t u32; typedef uint64_t u64;
static u32 ROWS[32]={0xf2bc7573, 0x59092a9d, 0xc443c8c2, 0x1d58483a, 0x1b7982bb, 0xa8882290, 0x74d0fd25, 0x00041402, 0x6879a8a5, 0xd65a6f1a, 0x7455fba3, 0x24508c1a, 0x3050a010, 0x68658ad5, 0x10a00735, 0x5e55690e, 0x6ab804a4, 0x00b01458, 0xf447af40, 0x00b07351, 0xa88c2290, 0x40d9d7bc, 0x40241486, 0x54058082, 0x6891afb9, 0x50ddf79e, 0x553080be, 0x28c180f8, 0x6ac8ae9e, 0xa6860e80, 0x20508c18, 0x10f01050};
u32 COLS[32];
struct Term{u32 a,b,c,d;};
static u64 rs;
static inline u64 rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline double rnd01(){ return (rnd()>>11)*(1.0/9007199254740992.0); }
const int MAXI=512, MAXS=96;
#include "greedy2.h"
#include "greedy3.h"
struct Greedy{
  uint8_t cnt[MAXI][MAXI];
  int parts[MAXS][70]; int np[MAXS];
  u64 has[MAXS][MAXI/64];
  vector<u32> bucket[MAXS+1];
  int ga[MAXI], gb[MAXI]; int ni;
  vector<array<int,3>> out; // recorded gates (op, a, b) op 1=or
  int finalItem[MAXS];
  inline void push(int x,int y,int k){ if(k>=2) bucket[k].push_back((u32)x<<16|y); }
  inline void inc(int x,int y){ if(x>y) swap(x,y); int k=++cnt[x][y]; push(x,y,k);}
  inline void dec(int x,int y){ if(x>y) swap(x,y); int k=--cnt[x][y]; push(x,y,k);}
  // returns number of OR gates; if record, fills ga/gb and chain gates
  int run(const u64* sets,int ns,bool record){
    ni=64;
    for(int k=0;k<=MAXS;k++) bucket[k].clear();
    vector<pair<int,int>> touched;
    for(int s=0;s<ns;s++){ np[s]=0; memset(has[s],0,sizeof(has[s])); u64 m=sets[s]; while(m){int z=__builtin_ctzll(m); m&=m-1; parts[s][np[s]++]=z; has[s][0]|=1ULL<<z;} }
    // init counts
    static uint8_t c0[64][64]; memset(c0,0,sizeof(c0));
    for(int s=0;s<ns;s++) for(int i=0;i<np[s];i++) for(int j=i+1;j<np[s];j++) c0[parts[s][i]][parts[s][j]]++;
    for(int x=0;x<64;x++) for(int y=x+1;y<64;y++){ cnt[x][y]=c0[x][y]; if(c0[x][y]>=2) bucket[c0[x][y]].push_back((u32)x<<16|y);} 
    int gates=0; int top=MAXS;
    vector<int> newitems;
    while(true){
      int a=-1,b=-1;
      while(top>=2){
        auto &B=bucket[top];
        if(B.empty()){top--;continue;}
        size_t idx=rnd()%B.size(); u32 e=B[idx]; B[idx]=B.back(); B.pop_back();
        int x=e>>16,y=e&0xffff;
        if(cnt[x][y]==top){a=x;b=y;break;}
      }
      if(a<0) break;
      int c=ni++; ga[c]=a; gb[c]=b; gates++; newitems.push_back(c);
      for(int x=0;x<c;x++) cnt[x][c]=0;
      for(int s=0;s<ns;s++){
        if((has[s][a>>6]>>(a&63)&1) && (has[s][b>>6]>>(b&63)&1)){
          // remove a,b
          int w=0;
          for(int i=0;i<np[s];i++){int x=parts[s][i]; if(x!=a&&x!=b) parts[s][w++]=x;}
          np[s]=w;
          has[s][a>>6]&=~(1ULL<<(a&63)); has[s][b>>6]&=~(1ULL<<(b&63));
          for(int i=0;i<w;i++){int x=parts[s][i]; dec(a,x); dec(b,x); inc(x,c);}
          parts[s][np[s]++]=c; has[s][c>>6]|=1ULL<<(c&63);
        }
      }
      cnt[a][b]=0;
      top=min(MAXS,top+1); // counts for new item pairs can't exceed old top, but keep safe
      while(top<MAXS && !bucket[top+1].empty()) top++;
    }
    // cleanup cnt for items >=64 not needed (we zero column on creation); but rows x<64.. cnt[x][y] for y>=64 zeroed on creation of y. ok
    if(record){ out.clear(); for(int c=64;c<ni;c++) out.push_back({1,ga[c],gb[c]}); }
    int extra=0;
    for(int s=0;s<ns;s++){
      if(np[s]>1) extra+=np[s]-1;
      if(record){
        int cur=parts[s][0];
        for(int i=1;i<np[s];i++){ out.push_back({1,cur,parts[s][i]}); cur=64+(int)out.size()-1; }
        finalItem[s]=cur;
      }
    }
    return gates+extra;
  }
};
int TM=22; double LAMBDA=2.5;
vector<Term> st;
Greedy3 G;
static inline bool active(const Term&t){ return (t.a|t.b) && (t.c|t.d); }
int uncovered(const vector<Term>&s){
  u32 cov[32]; memset(cov,0,sizeof(cov));
  for(auto&t:s){ if(!active(t)) continue; u32 m=t.a; while(m){int u=__builtin_ctz(m); m&=m-1; cov[u]|=t.d;} m=t.c; while(m){int u=__builtin_ctz(m); m&=m-1; cov[u]|=t.b;} }
  int U=0; for(int u=0;u<32;u++) U+=__builtin_popcount(ROWS[u]&~cov[u]); return U;
}
int orcost(const vector<Term>&s,int&nt,bool record=false,int reps=1){
  u64 sets[MAXS]; int ns=0; nt=0;
  for(auto&t:s){ if(!active(t)) continue; nt++; sets[ns++]=(u64)t.a|((u64)t.b<<32); sets[ns++]=(u64)t.c|((u64)t.d<<32); }
  int best=1e9; for(int r=0;r<reps;r++){ int g=G.run(sets,ns,record); best=min(best,g);} return best;
}
int MODE=0;
double cost(const vector<Term>&s,int&gatesTotal,int&U){
  if(MODE==1){ int I=0; for(auto&t:s) if(active(t)) I+=__builtin_popcount(t.a)+__builtin_popcount(t.b)+__builtin_popcount(t.c)+__builtin_popcount(t.d); U=uncovered(s); gatesTotal=I-1; return gatesTotal+LAMBDA*U; }
  int nt; int oc=orcost(s,nt); U=uncovered(s); gatesTotal=oc+(nt?2*nt-1:0); return gatesTotal+LAMBDA*U;
}
// valid additions masks
static inline u32 commonN(u32 rowsMask){ u32 r=0xffffffff; while(rowsMask){int u=__builtin_ctz(rowsMask); rowsMask&=rowsMask-1; r&=ROWS[u];} return r; }
static inline u32 commonNc(u32 colsMask){ u32 r=0xffffffff; while(colsMask){int v=__builtin_ctz(colsMask); colsMask&=colsMask-1; r&=COLS[v];} return r; }
void dump(const vector<Term>&s,FILE*f,int total){
  int nt; 
  // record best of several greedy runs equal to total
  u64 sets[MAXS]; int ns=0; nt=0;
  for(auto&t:s){ if(!active(t)) continue; nt++; sets[ns++]=(u64)t.a|((u64)t.b<<32); sets[ns++]=(u64)t.c|((u64)t.d<<32); }
  int g=G.run(sets,ns,true);
  fprintf(f,"SOL %d (regreedy %d) terms %d\n",total,g+2*nt-1,nt); if(MODE==1) fprintf(stderr,"   inc %d -> gates %d terms %d\n",total,g+2*nt-1,nt);
  for(auto&t:s) if(active(t)) fprintf(f,"T %x %x %x %x\n",t.a,t.b,t.c,t.d);
  vector<array<int,3>> o=G.out; vector<int> andg;
  for(int i=0;i<nt;i++){ o.push_back({0,G.finalItem[2*i],G.finalItem[2*i+1]}); andg.push_back(64+(int)o.size()-1); }
  int cur=andg[0]; for(int i=1;i<nt;i++){ o.push_back({1,cur,andg[i]}); cur=64+(int)o.size()-1; }
  fprintf(f,"C %d out %d :",(int)o.size(),cur); for(auto&e:o) fprintf(f," (%d,%d,%d)",e[0],e[1],e[2]); fprintf(f,"\nEND\n"); fflush(f);
}
static inline bool validTerm(const Term&t){
  if((t.a&t.c)||(t.b&t.d)) return false;
  u32 m=t.a; while(m){int u=__builtin_ctz(m); m&=m-1; if(t.d&~ROWS[u]) return false;}
  m=t.c; while(m){int u=__builtin_ctz(m); m&=m-1; if(t.b&~ROWS[u]) return false;}
  return true;
}
static int newCells(const Term&t,const u32*unc){
  int g=0; u32 m=t.a; while(m){int u=__builtin_ctz(m); m&=m-1; g+=__builtin_popcount(unc[u]&t.d);} 
  m=t.c; while(m){int u=__builtin_ctz(m); m&=m-1; g+=__builtin_popcount(unc[u]&t.b&~((t.a>>u&1)?t.d:0));}
  return g;
}
void greedyInit(vector<Term>&s,int tries,double thr){
  u32 unc[32]; for(int u=0;u<32;u++) unc[u]=ROWS[u];
  int slot=0;
  while(true){
    int U=0; for(int u=0;u<32;u++) U+=__builtin_popcount(unc[u]); if(!U) break;
    if(slot>=(int)s.size()) break;
    Term best{0,0,0,0}; double bs=-1;
    for(int tr=0;tr<tries;tr++){
      int k=rnd()%U; int uu=0,vv=0; for(int u=0;u<32;u++){int c=__builtin_popcount(unc[u]); if(k<c){ u32 m=unc[u]; while(k--) m&=m-1; uu=u; vv=__builtin_ctz(m); break;} k-=c;}
      Term t{1u<<uu,0,0,1u<<vv}; int cur=newCells(t,unc); Term pb=t; double sc=cur/(2.0+thr);
      while(true){
        int bg=0; Term bt=t; int nb=0;
        for(int f=0;f<4;f++) for(int z=0;z<32;z++){
          Term n=t; u32*p=f==0?&n.a:f==1?&n.b:f==2?&n.c:&n.d; if(*p>>z&1) continue; *p|=1u<<z; if(!validTerm(n)) continue;
          int g=newCells(n,unc)-cur; if(g>bg){bg=g;bt=n;nb=1;} else if(g==bg && g>0){ nb++; if(rnd()%nb==0) bt=n; }
        }
        if(bg<1) break; t=bt; cur+=bg;
        int sz=__builtin_popcount(t.a)+__builtin_popcount(t.b)+__builtin_popcount(t.c)+__builtin_popcount(t.d);
        double s2=(double)cur/(sz+thr); if(s2>sc){sc=s2;pb=t;}
      }
      t=pb;
      if(sc>bs){bs=sc;best=t;}
    }
    s[slot++]=best; fprintf(stderr,"term %d: %x %x %x %x score %.2f U %d\n",slot,best.a,best.b,best.c,best.d,bs,U);
    u32 m=best.a; while(m){int u=__builtin_ctz(m); m&=m-1; unc[u]&=~best.d;} m=best.c; while(m){int u=__builtin_ctz(m); m&=m-1; unc[u]&=~best.b;}
  }
}
int main(int argc,char**argv){
  u64 seed=atoll(argv[1]); double secs=atof(argv[2]); const char* init=argc>3?argv[3]:"-"; const char* outf=argv[4];
  double T0=argc>5?atof(argv[5]):0.8, T1=argc>6?atof(argv[6]):0.15; double period=argc>7?atof(argv[7]):3e6;
  if(argc>8) LAMBDA=atof(argv[8]); if(argc>9) TM=atoi(argv[9]); int COMP=argc>10?atoi(argv[10]):0; double thr=argc>11?atof(argv[11]):2; if(argc>12) MODE=atoi(argv[12]);
  if(COMP) for(int u=0;u<32;u++) ROWS[u]=~ROWS[u];
  rs=seed*0x9E3779B97F4A7C15ULL+12345; for(int i=0;i<10;i++) rnd(); G.salt=rnd();
  for(int v=0;v<32;v++){ COLS[v]=0; for(int u=0;u<32;u++) if(ROWS[u]>>v&1) COLS[v]|=1u<<u; }
  st.assign(TM,Term{0,0,0,0});
  if(!strcmp(init,"greedy")) greedyInit(st,300,thr); else if(strcmp(init,"-")){ FILE*f=fopen(init,"r"); int i=0; unsigned a,b,c,d; while(i<TM && fscanf(f,"%x %x %x %x",&a,&b,&c,&d)==4) st[i++]=Term{a,b,c,d}; fclose(f);} 
  FILE*fo=fopen(outf,"a");
  int gt,U; double cur=cost(st,gt,U); int bestFeasible=(U==0)?gt:1000000;
  fprintf(stderr,"init gates %d uncovered %d\n",gt,U);
  auto t0=chrono::steady_clock::now(); long it=0; long acc=0;
  while(true){
    if((it&1023)==0){ double el=chrono::duration<double>(chrono::steady_clock::now()-t0).count(); if(el>secs) break; }
    double ph=fmod((double)it,period)/period; double T=T0*pow(T1/T0,ph);
    it++;
    vector<Term> nw=st; int nm=1+(rnd()%4==0);
    bool ok=true;
    for(int m=0;m<nm;m++){
      int i=rnd()%TM; Term&t=nw[i]; int side=rnd()&1; // 0: P, 1: Q
      u32 &mr=side? t.c:t.a, &mc=side? t.d:t.b; u32 orow=side? t.a:t.c, ocol=side? t.b:t.d;
      u32 candR=~orow & commonNc(ocol) ; // rows adjacent to all opposite cols
      u32 candC=~ocol & commonN(orow);
      // members can be removed; candidates not members can be added
      u64 pool=(u64)(candR|mr)|((u64)(candC|mc)<<32);
      // bias: half the time pick only among members or only among addable
      if(!pool){ok=false;break;}
      int k=rnd()%__builtin_popcountll(pool); u64 p=pool; while(k--) p&=p-1; int z=__builtin_ctzll(p);
      if(z<32) mr^=1u<<z; else mc^=1u<<(z-32);
    }
    if(!ok) continue;
    int gt2,U2; double c2=cost(nw,gt2,U2);
    if(c2<=cur || rnd01()<exp((cur-c2)/T)){
      st=nw; cur=c2; acc++; gt=gt2; U=U2;
      if(U2==0 && gt2<bestFeasible){ bestFeasible=gt2; fprintf(stderr,"[%llu] it %ld best %d T %.3f\n",(unsigned long long)seed,it,gt2,T); dump(st,fo,gt2); }
    }
    if(it%2000000==0) fprintf(stderr,"[%llu] it %ld cur %.1f (g %d U %d) best %d acc %.3f\n",(unsigned long long)seed,it,cur,gt,U,bestFeasible,(double)acc/it);

  }
  fprintf(stderr,"done it %ld best %d\n",it,bestFeasible);
}

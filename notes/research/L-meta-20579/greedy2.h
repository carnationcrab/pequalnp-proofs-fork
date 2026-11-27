// Greedy OR-sharing with absorb: a new gate c replaces, in every set T containing c, all parts of T inside c (if >=2).
struct Greedy2{
  uint8_t cnt[MAXI][MAXI];
  int parts[MAXS][70]; int np[MAXS];
  u64 mask[MAXI]; u64 setm[MAXS];
  vector<u32> bucket[MAXS+1];
  int ga[MAXI], gb[MAXI]; int ni;
  vector<array<int,3>> out; int finalItem[MAXS];
  double noise=0; // probability to pick from a lower bucket
  inline void push(int x,int y,int k){ if(k>=2) bucket[k].push_back((u32)x<<16|y); }
  inline void inc(int x,int y){ if(x>y) swap(x,y); int k=++cnt[x][y]; push(x,y,k);}
  inline void dec(int x,int y){ if(x>y) swap(x,y); int k=--cnt[x][y]; push(x,y,k);}
  int run(const u64* sets,int ns,bool record){
    ni=64; for(int i=0;i<64;i++) mask[i]=1ULL<<i;
    for(int k=0;k<=MAXS;k++) bucket[k].clear();
    for(int s=0;s<ns;s++){ np[s]=0; setm[s]=sets[s]; u64 m=sets[s]; while(m){int z=__builtin_ctzll(m); m&=m-1; parts[s][np[s]++]=z;} }
    static uint8_t c0[64][64]; memset(c0,0,sizeof(c0));
    for(int s=0;s<ns;s++) for(int i=0;i<np[s];i++) for(int j=i+1;j<np[s];j++) c0[parts[s][i]][parts[s][j]]++;
    for(int x=0;x<64;x++) for(int y=x+1;y<64;y++){ cnt[x][y]=c0[x][y]; if(c0[x][y]>=2) bucket[c0[x][y]].push_back((u32)x<<16|y);} 
    int gates=0; int top=MAXS;
    while(true){
      int a=-1,b=-1;
      while(top>=2 && bucket[top].empty()) top--;
      int lvl=top;
      if(noise>0 && lvl>2 && rnd01()<noise){ int l2=lvl-1; while(l2>=2 && bucket[l2].empty()) l2--; if(l2>=2) lvl=l2; }
      while(lvl>=2){
        auto &B=bucket[lvl];
        if(B.empty()){ lvl--; if(lvl<top && lvl>=2 && top>=2 && !bucket[top].empty()) lvl=top; continue;}
        size_t idx=rnd()%B.size(); u32 e=B[idx]; B[idx]=B.back(); B.pop_back();
        int x=e>>16,y=e&0xffff;
        if(cnt[x][y]==lvl){a=x;b=y;break;}
      }
      if(a<0) break;
      int c=ni++; ga[c]=a; gb[c]=b; gates++; mask[c]=mask[a]|mask[b];
      for(int x=0;x<c;x++) cnt[x][c]=0;
      u64 mc=mask[c];
      for(int s=0;s<ns;s++){
        if((setm[s]&mc)!=mc) continue;
        int k=0; for(int i=0;i<np[s];i++) if((mask[parts[s][i]]&~mc)==0) k++;
        if(k<2) continue;
        int rem[70],nr=0,keep[70],nk=0;
        for(int i=0;i<np[s];i++){int x=parts[s][i]; if((mask[x]&~mc)==0) rem[nr++]=x; else keep[nk++]=x;}
        for(int i=0;i<nr;i++){ for(int j=i+1;j<nr;j++) dec(rem[i],rem[j]); for(int j=0;j<nk;j++) dec(rem[i],keep[j]); }
        for(int j=0;j<nk;j++){ inc(keep[j],c); parts[s][j]=keep[j]; }
        parts[s][nk]=c; np[s]=nk+1;
      }
      top=MAXS;
    }
    if(record){ out.clear(); for(int c=64;c<ni;c++) out.push_back({1,ga[c],gb[c]}); }
    int extra=0;
    for(int s=0;s<ns;s++){
      if(np[s]>1) extra+=np[s]-1;
      if(record){ int cur=parts[s][0]; for(int i=1;i<np[s];i++){ out.push_back({1,cur,parts[s][i]}); cur=64+(int)out.size()-1; } finalItem[s]=cur; }
    }
    return gates+extra;
  }
};

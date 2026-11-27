// Deterministic greedy OR-sharing with absorb: ties broken by a salted hash of the gate's content.
struct Greedy3{
  uint8_t cnt[MAXI][MAXI];
  int parts[MAXS][70]; int np[MAXS];
  u64 mask[MAXI]; u64 setm[MAXS];
  vector<u64> heap; // (count<<48 | hash32<<16... ) store key and pair separately
  vector<pair<u64,u32>> pq;
  int ga[MAXI], gb[MAXI]; int ni; u64 salt=0x1234567;
  vector<array<int,3>> out; int finalItem[MAXS];
  inline u64 key(int x,int y,int k){ u64 m=mask[x]|mask[y]; u64 h=(m^salt)*0x9E3779B97F4A7C15ULL; h^=h>>29; h*=0xBF58476D1CE4E5B9ULL; h^=h>>32; return ((u64)k<<40)|(h&0xFFFFFFFFFFULL); }
  inline void push(int x,int y,int k){ if(k>=2){ pq.push_back({key(x,y,k),(u32)x<<16|y}); push_heap(pq.begin(),pq.end()); } }
  inline void inc(int x,int y){ if(x>y) swap(x,y); int k=++cnt[x][y]; push(x,y,k);}
  inline void dec(int x,int y){ if(x>y) swap(x,y); int k=--cnt[x][y]; push(x,y,k);}
  int run(const u64* sets,int ns,bool record){
    ni=64; for(int i=0;i<64;i++) mask[i]=1ULL<<i;
    pq.clear();
    for(int s=0;s<ns;s++){ np[s]=0; setm[s]=sets[s]; u64 m=sets[s]; while(m){int z=__builtin_ctzll(m); m&=m-1; parts[s][np[s]++]=z;} }
    static uint8_t c0[64][64]; memset(c0,0,sizeof(c0));
    for(int s=0;s<ns;s++) for(int i=0;i<np[s];i++) for(int j=i+1;j<np[s];j++) c0[parts[s][i]][parts[s][j]]++;
    for(int x=0;x<64;x++) for(int y=x+1;y<64;y++){ cnt[x][y]=c0[x][y]; if(c0[x][y]>=2) pq.push_back({key(x,y,c0[x][y]),(u32)x<<16|y}); }
    make_heap(pq.begin(),pq.end());
    int gates=0;
    while(!pq.empty()){
      pop_heap(pq.begin(),pq.end()); auto e=pq.back(); pq.pop_back();
      int a=e.second>>16,b=e.second&0xffff; int k=(int)(e.first>>40);
      if(cnt[a][b]!=k) continue;
      int c=ni++; ga[c]=a; gb[c]=b; gates++; mask[c]=mask[a]|mask[b];
      for(int x=0;x<c;x++) cnt[x][c]=0;
      u64 mc=mask[c];
      for(int s=0;s<ns;s++){
        if((setm[s]&mc)!=mc) continue;
        int kk=0; for(int i=0;i<np[s];i++) if((mask[parts[s][i]]&~mc)==0) kk++;
        if(kk<2) continue;
        int rem[70],nr=0,keep[70],nk=0;
        for(int i=0;i<np[s];i++){int x=parts[s][i]; if((mask[x]&~mc)==0) rem[nr++]=x; else keep[nk++]=x;}
        for(int i=0;i<nr;i++){ for(int j=i+1;j<nr;j++) dec(rem[i],rem[j]); for(int j=0;j<nk;j++) dec(rem[i],keep[j]); }
        for(int j=0;j<nk;j++){ inc(keep[j],c); parts[s][j]=keep[j]; }
        parts[s][nk]=c; np[s]=nk+1;
      }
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

// Replicated, degree-preserving perturbation of the *binary* address × hour graph.
// g++ -O3 -fopenmp -std=c++17 swap.cpp -o swap
// ./swap cache.csv > rewired.csv
#include <array>
#include <bitset>
#include <vector>
#include <cstdio>
#include <random>
#include <iostream>
#include <algorithm>
#include <cassert>
using namespace std;
using Mask=bitset<168>;
struct Network{
 vector<pair<int,int>> e;
 vector<Mask> mask;
 vector<int> deg;
 array<int,168> col{};
 int maxk;
 void add(int a,int b){
   if(a>=int(mask.size())) {mask.resize(a+1);deg.resize(a+1);}
   if(!mask[a][b]){e.emplace_back(a,b);mask[a][b]=1;deg[a]++;col[b]++;}
 }
 void check(){
   vector<int> rows(deg.size());array<int,168> cols{};
   for(auto [a,h]:e){assert(mask[a][h]);rows[a]++;cols[h]++;}
   assert(rows==deg&&cols==col);
   for(int a=0;a<int(deg.size());++a)assert(mask[a].count()==(size_t)deg[a]);
 }
 void bound(){
   maxk=0;
   for(int k=1;k<=168;k++){
     if(count_if(deg.begin(),deg.end(),[k](int d){return d>=k;})<k)break;
     if(count_if(col.begin(),col.end(),[k](int d){return d>=k;})<k)break;
     maxk=k;
   }
 }
 pair<int,int> peel()const{
   for(int k=maxk;k>=1;--k){
      vector<int> possible;
      for(int i=0;i<(int)deg.size();i++)if(deg[i]>=k)possible.push_back(i);
      Mask cols; cols.set();
      while(true){
        vector<int> keep;array<int,168> b{};
        for(int a:possible)if((mask[a]&cols).count()>=(size_t)k){
          keep.push_back(a);
          for(int i=0;i<168;i++)b[i]+=mask[a][i];
        }
        if((int)keep.size()<k)break;
        Mask nxt;for(int i=0;i<168;i++)if(cols[i]&&b[i]>=k)nxt.set(i);
        if((int)nxt.count()<k)break;
        if(nxt==cols)return {k,(int)keep.size()};
        cols=nxt;possible.swap(keep);
      }
   }
   return {0,0};
 }
};
int main(int argc, char**argv){
 assert(argc==2||argc==3); bool within=argc==3;FILE*in=fopen(argv[1],"r");assert(in);
 array<Network,3> data;
 int p,a,t,v;
 while(fscanf(in,"%d,%d,%d,%d",&p,&a,&t,&v)==4)data[p].add(a,t/60);
 fclose(in);
 cout<<"platform,replicate,proposals_per_edge,successful_swaps,k,core_addresses\n";
 for(int p=0;p<3;p++){
   data[p].bound();data[p].check(); auto[k,count]=data[p].peel();
   cout<<p<<",0,0,0,"<<k<<","<<count<<endl;
   struct Outcome{int n,k,c;};array<array<Outcome,2>,100> res{};
   #pragma omp parallel for num_threads(4) schedule(dynamic)
   for(int rep=1;rep<=99;rep++){
     Network s=data[p];mt19937 gen(379570u+10000u*p+rep);
     uniform_int_distribution<int> idx(0,(int)s.e.size()-1);
     array<vector<int>,7> groups;
     vector<array<int,7>> activity(s.deg.size());
     if(within) for(int i=0;i<(int)s.e.size();i++){
       auto [aa,hh]=s.e[i];groups[hh/24].push_back(i);activity[aa][hh/24]++;
     }
     int done=0,steps=0,kidx=0;
     for(int depth: {5,20}){
       for(;steps<depth*(int)s.e.size();++steps){
         auto&u=s.e[idx(gen)];
         auto&pool=groups[u.second/24];
         int which=within ? pool[uniform_int_distribution<int>(0,(int)pool.size()-1)(gen)] : idx(gen);
         auto&w=s.e[which];
         int a1=u.first,a2=w.first,h1=u.second,h2=w.second;
         if(s.mask[a1][h2]||s.mask[a2][h1])continue;
         s.mask[a1][h1]=s.mask[a2][h2]=0;
         s.mask[a1][h2]=s.mask[a2][h1]=1;
         swap(u.second,w.second);++done;
       }
       s.check();
       if(within){
         auto current=activity;
         for(auto [ad,hr]:s.e)current[ad][hr/24]--;
         for(auto &r:current)for(auto val:r)assert(val==0);
       }
       auto [k,c]=s.peel();res[rep][kidx++]={done,k,c};
     }
   }
   for(int r=1;r<=99;r++)for(int j=0;j<2;j++){auto b=res[r][j];cout<<p<<","<<r<<","<<(j==0?5:20)<<","<<b.n<<","<<b.k<<","<<b.c<<"\n";}
 }
}

"""Compute observed k-cores without imposing a target size. No address identifiers are exported."""
from explore import *
import sys,math,json
from itertools import combinations
from pathlib import Path
from collections import deque
def verify(G,k):
    # Independently peel vertices below degree k or k+1 using a queue.
    deg=dict(G.degree())
    q=deque(u for u,n in deg.items() if n<k)
    while q:
        u=q.popleft()
        if u not in deg:continue
        del deg[u]
        for v in G[u]:
            if v in deg:
                deg[v]-=1
                if deg[v]==k-1:q.append(v)
    return set(deg)
def valid(g,k,h):
    assert verify(g,k)==set(h) and len(verify(g,k+1))==0
    assert min(dict(h.degree()).values())>=k
def compute(cache,ref,output):
    pdata=load(cache)
    result=[]
    for p,part in enumerate(pdata):
        name=['Pump.fun','Clanker','Four.meme'][p];plat=name.lower()
        Aset=set(map(int,part[:,0]))
        edges=[Counter()for day in range(7)]
        for a,t,v in part:edges[t//1440][int(a)]+=int(v)
        ids=sorted(Aset)
        def days_vec(i):return [r[i]for r in edges]
        hist=[r for r in csv.DictReader((ref/'creator_indices.csv').open()) if r['platform']==plat]
        kdata={};scales=[]
        for step in (60,30,120):
            g,k,km,h,cnt,a,b,w=kgraph(part,step)
            valid(g,km,h)
            if step==60: base=a
            span=sum(w[i]for i in a)
            scales.append(dict(minutes=step,two_core=sum(n for idx,n in cnt.items() if idx>=2),k=km,addresses=len(a),time_bins=len(b),links=h.size(),active_bins=len(g)-len(ids),share=span/float(part[:,2].sum()),jaccard_hour=len(a&base)/len(a|base),core_intersection=len(a&base),daily=[sum(r[i]for i in a)/sum(r.values()) for r in edges]))
            kdata[step]=g,k,km,h,cnt,a,b,w
        g,k,km,h,cnt,a,b,w=kdata[60]
        hour_map=sorted(["".join("1" if (-j-1) in g[ad] else "0" for j in range(168)) for ad in a],reverse=True)
        assert sum(s.count("1") for s in hour_map)==sum(len(g[ad]) for ad in a)
        dailies=[]
        for day,r in enumerate(edges):
            n=sum(r.values());hr=sum(x*x for x in r.values())/n**2;core_amt=sum(r[i] for i in a)
            lt,top=max((v,-i) for i,v in r.items());iscore=(-top in a)
            assert abs(hr-float(hist[day+1]['hhi']))<1e-11 and n==int(hist[day+1]['launches']) and len(r)==int(hist[day+1]['addresses'])
            s=part[part[:,1]//1440==day];gd,kd,m,h2,c2,a2,b2,w2=kgraph(s)
            valid(gd,m,h2)
            dailies.append(dict(october=8+day,addresses=len(r),launches=n,weekly_core_active=len(set(r)&a),weekly_core_launches=core_amt,weekly_core_share=core_amt/n,top_address_count=lt,top_share=lt/n,top_in_core=iscore,hhi=hr,day_core_order=m,day_core_addresses=len(a2),day_core_hours=len(b2),day_core_edges=h2.size(),day_core_launches=sum(r[i]for i in a2),day_core_retained=len(a2&prev) if day else None))
            prev=a2
        patterns=[]
        for core in (True,False):
            st=defaultdict(list)
            for i in ids:
                if core!=(i in a):continue
                m=''.join('1' if r[i]else '0'for r in edges)
                st[m].append(i)
            for m,z in sorted(st.items()):
                patterns.append(dict(core=core,pattern=m,addresses=len(z),launches=[sum(r[i]for i in z)for r in edges]))
            print(name,core,'patterns',len(st),'links',sum(m.count('1') for m in st),'most common',sorted([(len(z),m) for m,z in st.items()],reverse=True)[:4])
        ranks=sorted(ids,key=lambda i:-w[i]);heads=[{'count':w[t],'hours':len(g[t]),'coreness':k[t],'core':t in a} for t in ranks[:2]]
        nc=sum(w[i] for i in a)
        series=[[0,0,0,0]for i in range(168)]
        for i in ids:
            for j in g[i]:
                row=series[-j-1]
                row[0]+=1;row[1]+=int(i in a);wgt=g[i][j]['w'];row[2]+=wgt;row[3]+=int(i in a)*wgt
        core_edges=sum(1 for i in a for j in g[i] if j in b)
        assert core_edges==h.size()
        group=dict(name=name,incidence=hour_map,n=len(ids),launches=int(part[:,2].sum()),k=km,ranked=heads,address_hours=g.size(),hours=len(g)-len(ids),n_core=len(a),hours_core=len(b),links_core=h.size(),core_issues=nc,core_issue_share=nc/float(part[:,2].sum()),daily=dailies,patterns=patterns,coreness=dict(sorted(cnt.items())),all_hours=series,sensitivity=scales)
        print('K',km,'hours',len(g)-len(ids),'all',len(ids),'selected',len(a),'volume',nc,'leaders',heads)
        print('hour test',[(x['minutes'],x['k'],x['addresses'],round(x['share'],4),round(x['jaccard_hour'],3))for x in scales])
        print('active',[(d['weekly_core_active'],d['weekly_core_launches'])for d in dailies])
        refp={r['pattern'][1:]:(int(r['address_count']),int(r['weekly_launches']))for r in csv.DictReader((ref/'weekly_presence.csv').open()) if r['platform']==plat}
        assert set(refp)==set(r['pattern']for r in patterns)
        for m,(n,v)in refp.items():
            assert n==sum(r['addresses']for r in patterns if r['pattern']==m)
            assert v==sum(sum(r['launches'])for r in patterns if r['pattern']==m)
        result.append(group)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=1))
if __name__=='__main__':compute(*map(Path,sys.argv[1:4]))


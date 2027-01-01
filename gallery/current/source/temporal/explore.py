import numpy as np,networkx as nx
from collections import Counter,defaultdict
from pathlib import Path
import csv
def load(file):
    data=[np.loadtxt(file,delimiter=',',dtype=int)]
    return [data[0][data[0][:,0]==p,1:]for p in range(3)]
def kgraph(part,mins=60):
    graph=nx.Graph()
    for a,t,w in part:
        b=-(int(t)//mins+1)
        if graph.has_edge(a,b):graph[a][b]['w']+=int(w)
        else:graph.add_edge(int(a),b,w=int(w))
    k=nx.core_number(graph)
    km=max(k.values())
    h=nx.k_core(graph,km,core_number=k)
    cnt=Counter(k[a]for a in graph if a>=0)
    a={i for i in h if i>=0};b=set(h)-a
    w=dict(graph.degree(weight='w'))
    return graph,k,km,h,cnt,a,b,w

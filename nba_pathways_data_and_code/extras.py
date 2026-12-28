"""Five-season-window tests that count draftees who never played.
Usage (run after revision_analysis.py): python3 extras.py <folder with the csv files> revision_results.json extras_results.json"""
import sys, json, numpy as np, pandas as pd
from scipy.stats import fisher_exact
DATA, REV, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
R=json.load(open(REV))
def wilson(k,n,z=1.96):
    p=k/n; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den; return c-h,c+h
def newc(k1,n1,k2,n2):
    l1,u1=wilson(k1,n1); l2,u2=wilson(k2,n2); p1,p2=k1/n1,k2/n2
    return p1-p2-np.sqrt((p1-l1)**2+(u2-p2)**2), p1-p2+np.sqrt((u1-p1)**2+(p2-l2)**2)
out={}
for nm,(a,b,c,d) in {"all":(33,39,154,204),"era":(33,39,22,26),"lottery":(17,17,103,110)}.items():
    out[nm]={"fisher":float(fisher_exact([[a,b-a],[c,d-c]])[1]),"newcombe":[float(x) for x in newc(a,b,c,d)],"wilson_hs":wilson(a,b),"wilson_fr":wilson(c,d)}
# Holm recompute for table3 family excluding lottery season-5
ps=[(x['scope'],x['measure'],min(1,x['p'])) for x in R['holm_table3'] if not (x['scope']=='lottery' and x['measure']=='Played season 5')]
def holm(p):
    p=np.array(p); o=np.argsort(p); m=len(p); adj=np.empty(m); run=0
    for r,i in enumerate(o): run=max(run,(m-r)*p[i]); adj[i]=min(1,run)
    return adj
a=holm([x[2] for x in ps]); out['holm3']=[(s,n,round(p,4),round(float(q),3)) for (s,n,p),q in zip(ps,a)]; out['holm3_m']=len(ps)
# cluster bootstrap for primary-window titles
S=pd.read_csv(f'{DATA}/player_seasons.csv'); D=pd.read_csv(f'{DATA}/draft_table.csv')
D=D[~((D['class']=='fr')&D.full_name.isin(["Mark Eaton","Phil Walker","Jason Richardson"]))]
D=D.sort_values('SEASON').drop_duplicates('id',keep='last'); D=D[D.SEASON<=2021]
rows=[]
for _,p in D.iterrows():
    w=S[(S.player_id==p.id)&(S.season>p.SEASON)&(S.season<=p.SEASON+5)&S.champion]
    rows.append({"id":p.id,"cls":p['class'],"SEASON":p.SEASON,"t":int(len(w)>0),"teams":[(int(r.season),r.final_team) for _,r in w.iterrows()]})
W=pd.DataFrame(rows)
extra=[{"id":"x1","cls":"hs","SEASON":2001,"t":0,"teams":[]},{"id":"x2","cls":"hs","SEASON":2005,"t":0,"teams":[]},{"id":"x3","cls":"fr","SEASON":2010,"t":0,"teams":[]}]
W=pd.concat([W,pd.DataFrame(extra)],ignore_index=True)
def clus(sub):
    parent={i:i for i in sub.id}
    def f(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    by={}
    for _,r in sub.iterrows():
        for t in r.teams: by.setdefault(t,[]).append(r.id)
    for g in by.values():
        for x in g[1:]: parent[f(x)]=f(g[0])
    return sub.id.map(f).values
rng=np.random.default_rng(7)
def cb(a,b):
    def prep(s):
        c=clus(s); df=pd.DataFrame({"c":c,"y":s.t.values}).groupby("c").y.agg(["sum","count"]); return df["sum"].values,df["count"].values
    sa,na=prep(a); sb,nb=prep(b); d=[]
    for _ in range(10000):
        i=rng.integers(0,len(sa),len(sa)); j=rng.integers(0,len(sb),len(sb)); d.append(sa[i].sum()/na[i].sum()-sb[j].sum()/nb[j].sum())
    return [float(a.t.mean()),float(b.t.mean()),float(a.t.mean()-b.t.mean()),*[float(x) for x in np.percentile(d,[2.5,97.5])]]
H=W[W.cls=='hs']; F=W[W.cls=='fr']
out['title_cluster_all']=cb(H,F); out['title_cluster_era']=cb(H,F[F.SEASON<=2005])
print(n:=json.dumps(out,default=float,indent=0)); json.dump(out,open(OUT,'w'),default=float)

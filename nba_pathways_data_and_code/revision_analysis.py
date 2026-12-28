"""Reviewer-requested robustness analyses. Usage: python3 revision_analysis.py <repo_folder> <out.json>"""
import sys, json, itertools
import numpy as np, pandas as pd
from scipy.stats import fisher_exact, beta
REPO, OUT = sys.argv[1], sys.argv[2]
RNG = np.random.default_rng(20261227); B = 10_000
raw = pd.read_csv(f"{REPO}/draft_table.csv")
d = raw.sort_values("SEASON").drop_duplicates("id", keep="last").copy()
d = d[~((d["class"]=="fr") & d.full_name.isin(["Mark Eaton","Phil Walker","Jason Richardson"]))].copy()
d["first_year"]=d.FIRST_SEASON_ID.str[:4].astype(int)+1; d["last_year"]=d.LAST_SEASON_ID.str[:4].astype(int)+1
d["seasons"]=d.last_year-d.first_year+1
d["MPG"]=d.MIN/d.GP; d["PPG"]=d.PTS/d.GP
d["lottery"]=(d.OVERALL_PICK<=14).astype(int)
d["title_any"]=(d.championship_count>0).astype(int); d["allstar_any"]=(d.all_star_count>0).astype(int)
ps = pd.read_csv(f"{REPO}/player_seasons.csv")
R = {}
hs, fr = d[d["class"]=="hs"], d[d["class"]=="fr"]
hs_pre = hs[(~hs.is_active)&(hs.SEASON<=2005)]; fr_pre = fr[fr.SEASON<=2005]

# ---------- 1. title teams: who is on them (with and without LeBron)
champ = ps[ps.champion]
def title_teams(ids):
    t = champ[champ.player_id.isin(ids)]
    g = t.groupby(["season","final_team"]).player_id.apply(list)
    return g
name = dict(zip(d.id, d.full_name))
for label, ids in [("all37", set(hs.id)), ("samera36", set(hs_pre.id))]:
    g = title_teams(ids)
    R[f"title_teams_{label}"] = {"n_titles_player_total": int(sum(len(v) for v in g)),
        "n_title_seasons": int(len(g)),
        "teams_2plus": [[int(s), t, [name[i] for i in v]] for (s,t),v in g.items() if len(v)>=2],
        "all": [[int(s), t, [name[i] for i in v]] for (s,t),v in g.items()]}
gf = title_teams(set(fr_pre.id))
R["title_teams_fr_samera"] = [[int(s),t,[name[i] for i in v]] for (s,t),v in gf.items()]

# ---------- 2. cluster bootstrap for championships (players on same title team-season share a cluster)
def clusters(sub):
    parent = {i:i for i in sub.id}
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    t = champ[champ.player_id.isin(set(sub.id))]
    for _, g in t.groupby(["season","final_team"]).player_id:
        g = list(g)
        for a in g[1:]: parent[find(a)] = find(g[0])
    return sub.id.map(find).values
def cluster_boot(a, b, col):
    out=[]
    ca, cb = clusters(a), clusters(b)
    def prep(sub, cl):
        df = pd.DataFrame({"c":cl,"y":sub[col].values}); g=df.groupby("c").y.agg(["sum","count"]); return g["sum"].values, g["count"].values
    sa, na = prep(a, ca); sb, nb = prep(b, cb)
    diffs=[]
    for _ in range(B):
        ia=RNG.integers(0,len(sa),len(sa)); ib=RNG.integers(0,len(sb),len(sb))
        diffs.append(sa[ia].sum()/na[ia].sum() - sb[ib].sum()/nb[ib].sum())
    diffs=np.array(diffs); lo,hi=np.percentile(diffs,[2.5,97.5])
    return {"a":float(a[col].mean()),"b":float(b[col].mean()),"diff":float(a[col].mean()-b[col].mean()),
            "lo":float(lo),"hi":float(hi),"n_clusters_a":int(len(sa)),"n_clusters_b":int(len(sb)),"sig":bool(lo>0 or hi<0)}
def plain_boot(a, b, col):
    x,y=a[col].values.astype(float), b[col].values.astype(float)
    ia=RNG.integers(0,len(x),(B,len(x))); ib=RNG.integers(0,len(y),(B,len(y)))
    diffs=x[ia].mean(1)-y[ib].mean(1); lo,hi=np.percentile(diffs,[2.5,97.5])
    return {"diff":float(x.mean()-y.mean()),"lo":float(lo),"hi":float(hi)}
R["champ_cluster"] = {c: {"cluster": cluster_boot(hs_pre, fr_pre, c), "plain": plain_boot(hs_pre, fr_pre, c)}
                      for c in ["championship_count","title_any"]}
# same, without top-3 stars
top3 = hs_pre.sort_values("all_star_count",ascending=False).head(3); hs_trim = hs_pre.drop(top3.index)
R["champ_cluster_trim"] = {c: {"cluster": cluster_boot(hs_trim, fr_pre, c), "plain": plain_boot(hs_trim, fr_pre, c)}
                      for c in ["championship_count","title_any"]}
R["top3"]=top3.full_name.tolist()

# ---------- 3. five-season window with all draftees; titles in window (cluster)
def build_window(dd):
    rows=[]
    for _, p in dd.iterrows():
        w = ps[(ps.player_id==p.id)&(ps.season>p.SEASON)&(ps.season<=p.SEASON+5)]
        gp,mp,pts=w.g.sum(),w.mp.sum(),w.pts.sum()
        rows.append({"id":p.id,"class":p["class"],"SEASON":p.SEASON,"lottery":p.lottery,"w_gp":gp,"w_mpg":mp/gp if gp else 0.0,
          "w_ppg":pts/gp if gp else 0.0,"w_pts":pts,"w_in_year5":int(((w.season==p.SEASON+5)&(w.g>0)).any()),
          "w_allstar_any":int(w.all_star.any()),"title_any_w":int(w.champion.any()),"played":1})
    return pd.DataFrame(rows)
win = build_window(d[d.SEASON<=2021])
wh, wf = win[win["class"]=="hs"], win[win["class"]=="fr"]
# window championships, plain vs cluster, using window titles
def window_cluster(a,b):
    # clusters from window title seasons only
    def cl(sub):
        parent={i:i for i in sub.id}
        def find(x):
            while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
            return x
        for _,p in sub.iterrows():
            pass
        t=[]
        for i,s in zip(sub.id,sub.SEASON):
            w=ps[(ps.player_id==i)&(ps.season>s)&(ps.season<=s+5)&(ps.champion)]
            for _,r in w.iterrows(): t.append((r.season,r.final_team,i))
        df=pd.DataFrame(t,columns=["s","t","i"])
        for _,g in df.groupby(["s","t"]).i:
            g=list(g)
            for x in g[1:]: parent[find(x)]=find(g[0])
        return sub.id.map(find).values
    out={}
    for nm,(x,y) in {"cluster":(a,b)}.items():
        ca,cb=cl(a),cl(b)
        def prep(sub,c):
            df=pd.DataFrame({"c":c,"y":sub.title_any_w.values}); g=df.groupby("c").y.agg(["sum","count"]); return g["sum"].values,g["count"].values
        sa,na=prep(a,ca); sb,nb=prep(b,cb); diffs=[]
        for _ in range(B):
            ia=RNG.integers(0,len(sa),len(sa)); ib=RNG.integers(0,len(sb),len(sb))
            diffs.append(sa[ia].sum()/na[ia].sum()-sb[ib].sum()/nb[ib].sum())
        lo,hi=np.percentile(diffs,[2.5,97.5]); out=dict(diff=float(a.title_any_w.mean()-b.title_any_w.mean()),lo=float(lo),hi=float(hi))
    return out
R["window_title_cluster_all"]=window_cluster(wh,wf)
R["window_title_cluster_era"]=window_cluster(wh,wf[wf.SEASON<=2005])
R["window_title_plain_all"]=plain_boot(wh.rename(columns={"title_any_w":"t"}),wf.rename(columns={"title_any_w":"t"}),"t")
R["window_title_plain_era"]=plain_boot(wh.rename(columns={"title_any_w":"t"}),wf[wf.SEASON<=2005].rename(columns={"title_any_w":"t"}),"t")

# ---------- 4. lottery 17/17 : exact methods
lh, lf = wh[wh.lottery==1], wf[wf.lottery==1]
k1,n1=int(lh.w_in_year5.sum()),len(lh); k2,n2=int(lf.w_in_year5.sum()),len(lf)
def cp(k,n,a=0.05):
    lo = 0 if k==0 else beta.ppf(a/2,k,n-k+1); hi = 1 if k==n else beta.ppf(1-a/2,k+1,n-k); return float(lo),float(hi)
def wilson(k,n,z=1.96):
    p=k/n; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den; return c-h,c+h
l1,u1=wilson(k1,n1); l2,u2=wilson(k2,n2); p1,p2=k1/n1,k2/n2
newc=(p1-p2-np.sqrt((p1-l1)**2+(u2-p2)**2), p1-p2+np.sqrt((u1-p1)**2+(p2-l2)**2))
R["lottery_y5"]={"k_hs":k1,"n_hs":n1,"k_fr":k2,"n_fr":n2,"p_hs":p1,"p_fr":p2,
  "cp_hs":cp(k1,n1),"cp_fr":cp(k2,n2),"fisher_p":float(fisher_exact([[k1,n1-k1],[k2,n2-k2]])[1]),
  "newcombe_diff":[float(newc[0]),float(newc[1])]}
# also whole-window and same-era year-5 exact tests
for nm,(a,b) in {"all":(wh,wf),"era":(wh,wf[wf.SEASON<=2005])}.items():
    ka,na=int(a.w_in_year5.sum()),len(a); kb,nb=int(b.w_in_year5.sum()),len(b)
    R[f"y5_{nm}"]={"ka":ka,"na":na,"kb":kb,"nb":nb,"fisher_p":float(fisher_exact([[ka,na-ka],[kb,nb-kb]])[1])}

# ---------- 5. never-played draftees
hsd = pd.read_csv(f"{REPO}/hs_draftees.csv"); frt = pd.read_csv(f"{REPO}/freshman_tags.csv")
R["never_hs"]=[]; R["never_fr"]=[]
import re
def nm(x):
    x=re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?","",str(x).lower()); return re.sub(r"[^a-z]","",x)
inh={nm(x) for x in hs.full_name}; inf={nm(x) for x in fr.full_name}|{nm(x) for x in ["Mark Eaton","Phil Walker","Jason Richardson"]}
hs_never=hsd[hsd.player.isin(['Ousmane Cisse','Ricky Sanchez'])]; fr_never=frt[frt.player.isin(['Tiny Gallon','Thomas Sorber'])]  # unmatched by draft year+pick and name
R["never_hs"]=hs_never[["season","pick","player"]].values.tolist(); R["never_fr"]=fr_never[["season","pick","player"]].values.tolist()
R["draftee_counts"]={"hs_total":int(len(hs)+len(hs_never)),"hs_never":int(len(hs_never)),
                     "fr_total":int(len(fr)+len(fr_never)),"fr_never":int(len(fr_never))}
# add never-played as zero rows in the window design (drafted <=2021)
add=[]
for g,df_ in [("hs",hs_never),("fr",fr_never)]:
    for _,r in df_.iterrows():
        if r.season<=2021: add.append({"id":"x_"+r.player,"class":g,"SEASON":r.season,"lottery":int(r.pick<=14),"w_gp":0,"w_mpg":0.0,"w_ppg":0.0,"w_pts":0,"w_in_year5":0,"w_allstar_any":0,"title_any_w":0,"played":0})
win2=pd.concat([win,pd.DataFrame(add)],ignore_index=True)
def blk(a,b):
    o={"n_a":len(a),"n_b":len(b)}
    for c in ["w_gp","w_mpg","w_ppg","w_pts","w_in_year5","w_allstar_any","title_any_w"]:
        o[c]=plain_boot(a.rename(columns={c:"v"}),b.rename(columns={c:"v"}),"v"); o[c]["a"]=float(a[c].mean()); o[c]["b"]=float(b[c].mean())
    return o
R["window_with_never_all"]=blk(win2[win2["class"]=="hs"],win2[win2["class"]=="fr"])
R["window_with_never_era"]=blk(win2[win2["class"]=="hs"],win2[(win2["class"]=="fr")&(win2.SEASON<=2005)])
lot=win2[win2.lottery==1]
k1=int(lot[lot["class"]=="hs"].w_in_year5.sum()); n1=int((lot["class"]=="hs").sum()); k2=int(lot[lot["class"]=="fr"].w_in_year5.sum()); n2=int((lot["class"]=="fr").sum())
R["lottery_y5_with_never"]={"k_hs":k1,"n_hs":n1,"k_fr":k2,"n_fr":n2,"fisher_p":float(fisher_exact([[k1,n1-k1],[k2,n2-k2]])[1])}
# same-era (retired hs + all fr pre) with never-played as zero-season careers
def era_row(df_,g):
    return df_
# career length incl. never-played counted as 0 seasons, same-era
hs_pre_n = pd.concat([hs_pre[["seasons","championship_count","title_any","all_star_count","allstar_any"]], pd.DataFrame([{"seasons":0,"championship_count":0,"title_any":0,"all_star_count":0,"allstar_any":0}]*int((hs_never.season<=2005).sum()))])
fr_pre_n = pd.concat([fr_pre[["seasons","championship_count","title_any","all_star_count","allstar_any"]], pd.DataFrame([{"seasons":0,"championship_count":0,"title_any":0,"all_star_count":0,"allstar_any":0}]*int((fr_never.season<=2005).sum()))])
R["samera_with_never"]={"n_hs":len(hs_pre_n),"n_fr":len(fr_pre_n),**{c:plain_boot(hs_pre_n,fr_pre_n,c) | {"a":float(hs_pre_n[c].mean()),"b":float(fr_pre_n[c].mean())} for c in ["seasons","championship_count","title_any","all_star_count","allstar_any"]}}

# ---------- 6. multiple comparisons: Holm across Table 2 and Table 3 families
def pval(x,y,stat=np.mean):
    x,y=np.asarray(x,float),np.asarray(y,float)
    ia=RNG.integers(0,len(x),(B,len(x))); ib=RNG.integers(0,len(y),(B,len(y)))
    diffs=stat(x[ia],axis=1)-stat(y[ib],axis=1)
    p=2*min((diffs<=0).mean(),(diffs>=0).mean()); return float(max(p,1/B))
def holm(ps_):
    ps_=np.array(ps_); o=np.argsort(ps_); m=len(ps_); adj=np.empty(m); run=0
    for r,i in enumerate(o): run=max(run,(m-r)*ps_[i]); adj[i]=min(1,run)
    return adj
fam2=[("Draft pick","OVERALL_PICK"),("Age first season","FIRST_SEASON_PLAYER_AGE"),("Seasons spanned","seasons"),("Last-season age","LAST_SEASON_PLAYER_AGE"),
 ("Games played","GP"),("Minutes per game","MPG"),("Points per game","PPG"),("Career points","PTS"),("All-Star mean","all_star_count"),("Any All-Star","allstar_any"),
 ("Championships mean","championship_count"),("Any championship","title_any")]
p2=[pval(hs_pre[c],fr_pre[c]) for _,c in fam2]; a2=holm(p2)
R["holm_table2"]=[{"measure":n,"p":p,"holm_p":float(a)} for (n,_),p,a in zip(fam2,p2,a2)]
fam3=[("Games","w_gp",0),("MPG","w_mpg",1),("PPG","w_ppg",1),("Points","w_pts",0),("Played season 5","w_in_year5",0),("Any All-Star","w_allstar_any",0),("Any title","title_any_w",0)]
f3=[]; T3={}
scopes={"all":lambda g:(g[g["class"]=="hs"],g[g["class"]=="fr"]),
        "era":lambda g:(g[g["class"]=="hs"],g[(g["class"]=="fr")&(g.SEASON<=2005)]),
        "lottery":lambda g:(g[(g["class"]=="hs")&(g.lottery==1)],g[(g["class"]=="fr")&(g.lottery==1)])}
for scope,fn in scopes.items():
    a0,b0=fn(win2)
    for n,c,pg in fam3:
        if scope=="lottery" and c not in ("w_allstar_any","w_ppg","w_in_year5"): continue
        a,b=(a0[a0.played==1],b0[b0.played==1]) if pg else (a0,b0)
        pv=pval(a[c],b[c]); f3.append((scope,n,pv))
        bb=plain_boot(a.rename(columns={c:"v"}),b.rename(columns={c:"v"}),"v")
        T3[f"{scope}|{c}"]={"na":len(a),"nb":len(b),"a":float(a[c].mean()),"b":float(b[c].mean()),**bb}
R["table3_primary"]=T3
a3=holm([x[2] for x in f3])
R["holm_table3"]=[{"scope":s,"measure":n,"p":p,"holm_p":float(a)} for (s,n,p),a in zip(f3,a3)]
json.dump(R,open(OUT,"w"),indent=1,default=str)
print("done")

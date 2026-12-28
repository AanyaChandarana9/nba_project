"""Figure 4, counting draftees who never played.
Usage: python3 make_figure4.py <folder with the csv files> fig4_five_season_window.png"""
import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
S=pd.read_csv(f'{sys.argv[1]}/player_seasons.csv'); D=pd.read_csv(f'{sys.argv[1]}/draft_table.csv')
D=D[~((D['class']=='fr')&D.full_name.isin(["Mark Eaton","Phil Walker","Jason Richardson"]))].sort_values('SEASON').drop_duplicates('id',keep='last'); D=D[D.SEASON<=2021]
rows=[]
for _,p in D.iterrows():
    w=S[(S.player_id==p.id)&(S.season>p.SEASON)&(S.season<=p.SEASON+5)]
    rows.append({"cls":p['class'],"y5":int(((w.season==p.SEASON+5)&(w.g>0)).any()),"as":int(w.all_star.any()),"t":int(w.champion.any())})
rows+= [{"cls":"hs","y5":0,"as":0,"t":0}]*2+[{"cls":"fr","y5":0,"as":0,"t":0}]
W=pd.DataFrame(rows); wh,wf=W[W.cls=='hs'],W[W.cls=='fr']; print(len(wh),len(wf))
BLUE,ORANGE,INK,MUTED="#2a78d6","#eb6834","#222222","#6b6b6b"; rng=np.random.default_rng(3)
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.edgecolor":MUTED,"axes.labelcolor":INK,"xtick.color":MUTED,"ytick.color":MUTED,"axes.spines.top":False,"axes.spines.right":False})
def ci(x):
    x=np.asarray(x,float); m=x[rng.integers(0,len(x),(10000,len(x)))].mean(1); return x.mean(),*np.percentile(m,[2.5,97.5])
mil=[("y5","Still in the NBA in season 5"),("as","1+ All-Star selection"),("t","1+ championship")]
fig,ax=plt.subplots(figsize=(6.5,3.4))
for j,(c,n) in enumerate(mil):
    for sub,col,mk,off in [(wh,BLUE,"o",-0.13),(wf,ORANGE,"s",0.13)]:
        m,lo,hi=ci(sub[c]); ax.plot([lo,hi],[j+off]*2,color=col,lw=2); ax.plot(m,j+off,mk,color=col,ms=8,mec="white",mew=1)
ax.set_yticks(range(3)); ax.set_yticklabels([n for _,n in mil]); ax.invert_yaxis(); ax.set_xlim(0,1)
ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.set_xlabel("Share of draftees in their first five seasons (95% bootstrap interval)")
ax.xaxis.grid(True,color="#e5e5e5"); ax.set_axisbelow(True)
h1,=ax.plot([],[],"o",color=BLUE,label=f"Prep-to-pro (n = {len(wh)})"); h2,=ax.plot([],[],"s",color=ORANGE,label=f"One-and-done (n = {len(wf)})")
ax.legend(handles=[h1,h2],frameon=False,loc="lower center",bbox_to_anchor=(0.5,1.0),ncol=2)
fig.tight_layout(); fig.savefig(sys.argv[2],dpi=300)

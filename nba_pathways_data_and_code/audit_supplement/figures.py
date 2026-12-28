"""Generate all manuscript figures from the audited, derived CSVs and JSON."""
from pathlib import Path
import json, numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
P=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.5,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#24364a','xtick.color':'#24364a','ytick.color':'#24364a','figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white'})
colors={'hs':'#285E89','fr':'#A35732'}
labels={'hs':'Prep-to-pro','fr':'One-and-done'}
def save(fig,n):
 fig.savefig(P/n,dpi=230,bbox_inches='tight',pad_inches=.11);plt.close(fig)
a=pd.read_csv(P/'cohort_ledger.csv');a=a[a.status!='excluded']
fig,ax=plt.subplots(figsize=(7.6,2.8));x=np.arange(1993,2026)
for j,typ in enumerate(['hs','fr']):
 counts=a[a.path==typ].groupby('year').size().reindex(x,fill_value=0)
 ax.bar(x+(-.2 if j==0 else .2),counts,.4,color=colors[typ],label=labels[typ])
ax.axvline(2005.5,color='#4a5563',ls='--',lw=1.2);ax.text(2006.1,ax.get_ylim()[1]*.88,'2006 rule era',color='#4a5563',fontsize=9)
ax.set_xticks(x[::4]);ax.set_xlabel('Draft year');ax.set_ylabel('Draftees');ax.legend(frameon=False,ncol=2,loc='upper left',fontsize=9);ax.yaxis.grid(alpha=.16);ax.set_axisbelow(True)
fig.tight_layout();save(fig,'draft_cohorts.png')
# Distribution of cutoff points for ALL eligible draftees in exact overlapping years (not retired-only).
a=pd.read_csv(P/'analysis_same_era_cutoff.csv')
fig,ax=plt.subplots(figsize=(7.6,3.25));rng=np.random.default_rng(202703)
for y,typ in enumerate(['fr','hs']):
 r=a[a.path==typ].sort_values(['points','id']);points=r.points.to_numpy();jitter=rng.uniform(-.15,.15,len(r))
 ax.scatter(points,y+jitter,s=29,color=colors[typ],alpha=.76,edgecolor='white',linewidths=.25,zorder=3)
 med=np.median(points);ax.vlines(med,y-.25,y+.25,color='#171717',lw=2.4,zorder=4)
 ax.text(med,y+.33,f'Median {med:,.1f}' if med % 1 else f'Median {med:,.0f}',ha='center',va='bottom',fontsize=9,color='#171717')
 for _,row in r.nlargest(1,'points').iterrows():
  ax.text(row.points,y-.3,row.nba_name,ha='right',va='top',fontsize=9,color=colors[typ])
ax.set_yticks([0,1],['One-and-done (24)','Prep-to-pro (39)']);ax.set_ylim(-.53,1.57);ax.set_xlim(-1000,a.points.max()*1.07);ax.set_xlabel('Career regular-season points through 2025–26');ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v/1000:.0f}k' if v else '0'));ax.xaxis.grid(alpha=.15);ax.set_axisbelow(True)
fig.tight_layout();save(fig,'career_points_distribution.png')
# Point/range plot for binary milestones; title proportion is shown without independent-player CI.
x=json.load(open(P/'revised_results.json'))['cases']['primary']
fig,ax=plt.subplots(figsize=(7.6,3.25))
for j,typ in enumerate(['hs','fr']):
 q=x['summary'][typ];f=x['fifth'];n=q['n'];p=[q['fifth']/n,q['star_any']/n,q['title_any']/n];c=[f['h_ci' if typ=='hs' else 'f_ci'],x['star_wilson'][typ],None]
 y=np.arange(3)+(-.12 if j==0 else .12)
 for i,(v,ci) in enumerate(zip(p,c)):
  if ci:ax.errorbar(v*100,y[i],xerr=[[100*(v-ci[0])],[100*(ci[1]-v)]],fmt='o',color=colors[typ],capsize=3,lw=1.6,ms=6,label=labels[typ] if i==0 else None)
  else:ax.scatter(v*100,y[i],color=colors[typ],s=39,zorder=3)
  ax.text((ci[1] if ci else v)*100+1.6,y[i],f'{100*v:.1f}%',va='center',fontsize=9,color=colors[typ])
ax.set_yticks(range(3),['Played in fifth season','At least one All-Star','Championship-playoff\nparticipation']);ax.invert_yaxis();ax.set_ylim(2.52,-.53);ax.set_xlim(0,103);ax.set_xticks(range(0,101,20));ax.set_xlabel('Share of draftees (%)');ax.xaxis.grid(alpha=.16);ax.set_axisbelow(True);ax.legend(frameon=False,ncol=2,loc='lower center',bbox_to_anchor=(.51,1.01),fontsize=9)
fig.tight_layout();save(fig,'five_season_milestones.png')

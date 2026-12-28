from pathlib import Path
import json, numpy as np, pandas as pd
from scipy.stats import fisher_exact, ttest_ind, norm
P=Path(__file__).resolve().parent
B=10000; rng=np.random.default_rng(202703)
d=pd.read_csv(P/'draft_table.csv').rename(columns={'class':'path','SEASON':'year','OVERALL_PICK':'pick'})
s=pd.read_csv(P/'player_seasons.csv')
assert not d.id.duplicated().any() and not s[['player_id','season']].duplicated().any()
s=s[s.season<=2026].copy()
assert set(s.player_id)<=set(d.id)
assert d.set_index('id').PTS.equals(s.groupby('player_id').pts.sum().reindex(d.id).set_axis(d.id)), 'points totals differ'
ex={'Steven Hunter':'Played two college seasons (1999–00 and 2000–01)','Stephen Jackson':'No college games; raw tag pick 42, NBA pick 43','Henry Walker':'Played two college seasons (2006–07 and 2007–08)','Ricky Ledo':'No college games','Shaedon Sharpe':'No college games'}
zero={(2001,46):'Ousmane Cisse',(2005,35):'Ricky Sánchez',(2010,47):'Tiny Gallon',(2025,15):'Thomas Sorber'}
ledger=[]
for typ,f in [('hs','hs_draftees.csv'),('fr','freshman_tags.csv')]:
 for _,r in pd.read_csv(P/f).iterrows():
  y,p=int(r.season),int(r.pick)
  hits=d[(d.path==typ)&(d.year==y)&(d.pick==p)]
  if r.player=='Stephen Jackson': hits=d[d.full_name=='Stephen Jackson']
  if len(hits)==1:
   hit=hits.iloc[0]; name=hit.full_name
   status='excluded' if name in ex else 'retained_verified'
   ledger.append(dict(path=typ,year=y,source_pick=p,nba_pick=int(hit.pick),source_name=r.player,nba_name=name,id=hit.id,school=r.school,status=status,reason=ex.get(name,'Verified against independent eligibility record; see audit CSVs')))
  elif (y,p) in zero and len(hits)==0:
   ledger.append(dict(path=typ,year=y,source_pick=p,nba_pick=p,source_name=r.player,nba_name=zero[y,p],id=f'no_{y}_{p}',school=r.school,status='retained_no_appearance',reason='No NBA regular-season appearance by cutoff; independently checked'))
  else: raise ValueError((typ,y,p,r.player,len(hits)))
l=pd.DataFrame(ledger); assert len(l)==319 and not l.id.duplicated().any()
assert set(d.id)==set(l[l.status!='retained_no_appearance'].id)
l.to_csv(P/'cohort_ledger.csv',index=False)
a=l[l.status!='excluded'].copy(); a['debut']=a.status!='retained_no_appearance'
a=a.rename(columns={'nba_pick':'pick'})
a['active_flag']=a.id.map(d.set_index('id').is_active).fillna(False).astype(bool)
a['entry_age']=a.id.map(d.set_index('id').FIRST_SEASON_PLAYER_AGE)
a['last_age']=a.id.map(d.set_index('id').LAST_SEASON_PLAYER_AGE)
a['span']=a.id.map(d.set_index('id').seasons_played).fillna(0)
def aggregate(roster, window=None, metric='playoff_champion'):
 z=s.merge(roster[['id','year']],left_on='player_id',right_on='id',how='inner')
 if window: z=z[(z.season>z.year)&(z.season<=z.year+window)]
 z=z[z.g>0].copy(); z['champion']=z[metric]
 agg=z.groupby('id').agg(points=('pts','sum'),minutes=('mp','sum'),games=('g','sum'),starts=('gs','sum'),seasons=('season','nunique'),titles=('champion','sum'),stars=('all_star','sum'))
 r=roster.merge(agg,left_on='id',right_index=True,how='left')
 for c in agg.columns:r[c]=r[c].fillna(0)
 r['title_any']=(r.titles>0).astype(int);r['star_any']=(r.stars>0).astype(int)
 r['fifth']=r.id.isin(z.loc[z.season==z.year+5,'id']).astype(int)
 r['ppg']=r.points/r.games.replace(0,np.nan);r['mpg']=r.minutes/r.games.replace(0,np.nan)
 return r,z
def wilson(k,n):
 p=k/n; z=norm.ppf(.975); den=1+z*z/n; center=(p+z*z/(2*n))/den; rad=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return max(0,center-rad),min(1,center+rad)
def prop(h,f):
 k,n=int(h.sum()),len(h); j,m=int(f.sum()),len(f); ph=k/n;pf=j/m; lh,uh=wilson(k,n);lf,uf=wilson(j,m)
 diff=ph-pf; lo=diff-np.sqrt((ph-lh)**2+(uf-pf)**2);hi=diff+np.sqrt((uh-ph)**2+(pf-lf)**2)
 return dict(h=k,f=j,nh=n,nf=m,diff=diff,ci=[lo,hi],h_ci=[lh,uh],f_ci=[lf,uf],p=fisher_exact([[k,n-k],[j,m-j]]).pvalue)
def mean(h,f):
 h=np.asarray(h); f=np.asarray(f); diff=float(h.mean()-f.mean())
 bh=rng.choice(h,(B,len(h))).mean(axis=1);bf=rng.choice(f,(B,len(f))).mean(axis=1)
 return dict(h=float(h.mean()),f=float(f.mean()),diff=diff,ci=np.quantile(bh-bf,[.025,.975]).tolist(),p=float(ttest_ind(h,f,equal_var=False).pvalue))
def summarize(r):
 out={}
 for typ in ['hs','fr']:
  x=r[r.path==typ];out[typ]={'n':len(x),'debut':int(x.debut.sum())}
  for c in ['pick','entry_age','last_age','span','points','minutes','games','seasons','titles','stars','ppg','mpg']:
   out[typ][c]=float(x[c].mean())
  for c in ['title_any','star_any','fifth']:out[typ][c]=int(x[c].sum())
  out[typ]['median_points']=float(x.points.median())
  out[typ]['sd_points']=float(x.points.std(ddof=1));out[typ]['start_share']=float((x.starts/x.games.replace(0,np.nan)).mean())
 return out
def title(r,z):
 # One component per connected set of players sharing title team-season; singleton otherwise.
 ev=z[z.champion].copy();ev['event']=ev.season.astype(str)+' '+ev.final_team
 ids=list(r.id); ix={v:i for i,v in enumerate(ids)}; par=list(range(len(ids)))
 def find(i):
  while par[i]!=i: par[i]=par[par[i]];i=par[i]
  return i
 def union(i,j):par[find(i)]=find(j)
 for _,g in ev.groupby('event'):
  ixes=[ix[v] for v in g.id]
  for j in ixes[1:]:union(ixes[0],j)
 comp={}
 for i in range(len(ids)):comp.setdefault(find(i),[]).append(i)
 h=(r.path=='hs').to_numpy(); any_=r.title_any.to_numpy();cnt=r.titles.to_numpy()
 mat=np.array([[sum(h[ii]),sum(~h[ii]),sum(any_[ii]*h[ii]),sum(any_[ii]*~h[ii]),sum(cnt[ii]*h[ii]),sum(cnt[ii]*~h[ii])] for ii in map(np.array,comp.values())])
 b=mat[rng.integers(0,len(mat),(B,len(mat)))].sum(axis=1);b=b[(b[:,0]>0)&(b[:,1]>0)]
 dh=any_[h].mean()-any_[~h].mean(); dc=cnt[h].mean()-cnt[~h].mean()
 changes=[]
 for _,g in ev.groupby('event'):
  v=cnt.copy()
  for i in g.id:v[ix[i]]-=1
  changes.append(float((v[h]>0).mean()-(v[~h]>0).mean()))
 hs_ev=ev[ev.id.isin(r[r.path=='hs'].id)]; fr_ev=ev[ev.id.isin(r[r.path=='fr'].id)]
 names=r.set_index('id').nba_name
 multi={k:[names[v] for v in g.id] for k,g in hs_ev.groupby('event') if len(g)>=2}
 return dict(rate_gap=float(dh),mean_gap=float(dc),rate_range=np.quantile(b[:,2]/b[:,0]-b[:,3]/b[:,1],[.025,.975]).tolist(),mean_range=np.quantile(b[:,4]/b[:,0]-b[:,5]/b[:,1],[.025,.975]).tolist(),components=len(mat),multi_components=sum(len(v)>1 for v in comp.values()),valid_draws=len(b),leave_event=[min(changes),max(changes)] if changes else [],hs_events=hs_ev.event.nunique(),fr_events=fr_ev.event.nunique(),multi_hs=multi,events=len(ev.event.unique()),cross_events=len(set(hs_ev.event)&set(fr_ev.event)))
e=a[a.year<=2021]; same=a[a.year.between(1995,2005)]
old=same[same.debut & ~same.active_flag]
trim=old[~old.nba_name.isin(['Kobe Bryant','Kevin Garnett','Dwight Howard'])]
# The November historical definition (as tagged, 1993–2005; participants not flagged active)
raw=l[(l.status!='retained_no_appearance') & (l.nba_name!='Dion Glover')].copy().rename(columns={'nba_pick':'pick'})
raw['debut']=True;raw['active_flag']=raw.id.map(d.set_index('id').is_active)
raw['entry_age']=raw.id.map(d.set_index('id').FIRST_SEASON_PLAYER_AGE);raw['last_age']=raw.id.map(d.set_index('id').LAST_SEASON_PLAYER_AGE);raw['span']=raw.id.map(d.set_index('id').seasons_played)
rawold=raw[(raw.year<=2005)&~raw.active_flag]
rawtrim=rawold[~rawold.nba_name.isin(['Kobe Bryant','Kevin Garnett','Dwight Howard'])]
cases={'primary':(e,5),'appeared':(e[e.debut],5),'same_era':(same,5),'top14':(e[e.pick<=14],5),'historical':(old,None),'historical_trim':(trim,None),'same_era_cutoff':(same,None),'all_cutoff':(a,None),'november_raw_historical':(rawold,None),'november_raw_trim':(rawtrim,None)}
# Additional descriptive comparisons for combined revision, appended to preserve original seed sequence.
pre=a[a.year.between(1993,2005)]
pre_hist=pre[pre.debut & ~pre.active_flag]
pre_trim=pre_hist[~pre_hist.nba_name.isin(['Kobe Bryant','Kevin Garnett','Dwight Howard'])]
cases.update({'pre_rule':(pre,5),'pre_rule_cutoff':(pre,None),'pre_rule_historical':(pre_hist,None),'pre_rule_trim':(pre_trim,None),'participant_cutoff':(a[a.debut],None)})
out={'source_counts':l.groupby(['path','status']).size().unstack(fill_value=0).to_dict(),'cases':{},'primary_tests':{}}
for key,(roster,w) in cases.items():
 r,z=aggregate(roster,w, 'champion' if key.startswith('november_raw') else 'playoff_champion'); h=r[r.path=='hs'];f=r[r.path=='fr']
 obj={'summary':summarize(r),'title':title(r,z)}
 if w:
  obj['fifth']=prop(h.fifth,f.fifth)
  obj['star_wilson']={q:list(wilson(int(g.star_any.sum()),len(g))) for q,g in [('hs',h),('fr',f)]}
 if key=='primary':
  out['primary_tests']={'points':mean(h.points,f.points),'minutes':mean(h.minutes,f.minutes),'fifth':obj['fifth']}
  tests=out['primary_tests']; ordered=sorted(tests,key=lambda k:tests[k]['p']); prev=0
  for i,k in enumerate(ordered):
   prev=max(prev,min(1,(len(ordered)-i)*tests[k]['p']));tests[k]['holm']=prev
 out['cases'][key]=obj
 # Store player-level derived values for audit
 r.to_csv(P/f'analysis_{key}.csv',index=False)
# Same corrected roster, alternative historical regular-season proxy.
for key,(roster,w) in cases.items():
 if key.startswith('november_raw'): continue
 r,z=aggregate(roster,w,'champion')
 out['cases'][key]['proxy_title']=title(r,z)
 out['cases'][key]['proxy_summary']=summarize(r)
(P/'revised_results.json').write_text(json.dumps(out,indent=2,default=lambda o:o.item() if hasattr(o,'item') else str(o)))
print(json.dumps(out,indent=2,default=lambda o:o.item() if hasattr(o,'item') else str(o)))

"""Independent checks of saved outputs, using distinct implementations where possible."""
from pathlib import Path
import json, math, pandas as pd, numpy as np
from scipy.stats import hypergeom
from scipy.optimize import brentq
from scipy.stats import chi2
def invert_score(k,n):
 p=k/n; c=chi2.ppf(.95,1)
 def f(q): return (k-n*q)**2-n*q*(1-q)*c
 return (brentq(f,0,min(p,1-1e-10)) if k else 0.,brentq(f,max(p,1e-10),1) if k<n else 1.)
P=Path(__file__).resolve().parent
x=json.load(open(P/'revised_results.json')); a=pd.read_csv(P/'analysis_primary.csv'); s=pd.read_csv(P/'player_seasons.csv')
assert a.groupby('path').size().to_dict()=={'fr':204,'hs':39}
assert a.groupby('path').fifth.sum().to_dict()=={'fr':154,'hs':33}
for r in a.itertuples():
 z=s[(s.player_id==r.id)&s.season.between(r.year+1,r.year+5)]
 assert r.points==z.pts.sum() and r.minutes==z.mp.sum() and r.fifth==int(any(z.season==r.year+5))
 assert r.titles==z.playoff_champion.sum()
for k,v in x['cases'].items():
 if 'fifth' not in v:continue
 t=v['fifth']; n,m,h,f=t['nh'],t['nf'],t['h'],t['f']
 lh,uh=invert_score(h,n);lf,uf=invert_score(f,m)
 assert np.allclose(t['h_ci'],[lh,uh])
 assert np.allclose(t['f_ci'],[lf,uf])
 ph,pf=h/n,f/m
 assert np.allclose(t['ci'],[ph-pf-math.hypot(ph-lh,uf-pf),ph-pf+math.hypot(uh-ph,pf-lf)])
 # Fisher two-sided exact probability: sum hypergeometric outcomes no more likely than observed.
 support=np.arange(max(0,h+f-m),min(n,h+f)+1); probs=hypergeom.pmf(support,n+m,h+f,n); p=probs[probs<=hypergeom.pmf(h,n+m,h+f,n)+1e-12].sum()
 assert abs(p-t['p'])<1e-9
assert abs(x['primary_tests']['fifth']['holm']-3*x['primary_tests']['fifth']['p'])<1e-10
assert x['primary_tests']['points']['holm']==1 and x['primary_tests']['minutes']['holm']==1
assert x['cases']['historical']['title']['multi_hs']=={'2008 BOS':['Kevin Garnett','Kendrick Perkins'],'2009 LAL':['Kobe Bryant','Andrew Bynum'],'2010 LAL':['Kobe Bryant','Andrew Bynum'],'2011 DAL':['Tyson Chandler','DeShawn Stevenson'],'2020 LAL':['Dwight Howard','J.R. Smith']}
assert x['cases']['historical_trim']['title']['rate_range'][0]<0<x['cases']['historical_trim']['title']['rate_range'][1]
assert x['cases']['primary']['title']['rate_range'][0]<0<x['cases']['primary']['title']['rate_range'][1]
assert len(pd.read_csv(P/'college_eligibility_audit.csv'))==280
assert len(pd.read_csv(P/'championship_proxy_only.csv'))==8
print('PASS: roster counts; every primary player-season window; Wilson/Newcombe independent score-test inversion; Fisher hypergeometric enumeration; Holm; five team events; championship sensitivity; eligibility and proxy records.')
# Combined manuscript additions.
assert x['cases']['pre_rule']['fifth']['nh']==39 and x['cases']['pre_rule']['fifth']['nf']==26
assert x['cases']['pre_rule']['fifth']['h']==33 and x['cases']['pre_rule']['fifth']['f']==22
assert x['cases']['same_era']['fifth']['f']==21 and x['cases']['same_era']['fifth']['nf']==24
assert x['cases']['pre_rule_historical']['summary']['fr']['n']==26
assert x['cases']['pre_rule_historical']['summary']['fr']['title_any']==2
assert abs(x['cases']['pre_rule_trim']['title']['rate_range'][0])<1e-10
assert len(x['cases']['same_era_cutoff']['title']['multi_hs'])==7
assert not s.loc[(s.player_id=='looneke01')&(s.season==2017),'playoff_champion'].iloc[0]
print('PASS: additional pre-rule cohort, overlapping years, seven James-included teams, and 2017 Looney correction.')

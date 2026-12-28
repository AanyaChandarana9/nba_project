from pathlib import Path
import json, re, unicodedata, pandas as pd
P=Path(__file__).resolve().parent
def read(n): return pd.read_csv(P/n)
def save(x,n): x.to_csv(P/n,index=False)
def norm(x):
 return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',x.lower()).encode('ascii','ignore').decode())
d=read('draft_table_original.csv'); s=read('player_seasons_original.csv'); f=read('freshman_tags_original.csv')
f=pd.concat([f,pd.DataFrame([dict(season=1999,pick=20,player='Dion Glover',school='Georgia Tech',source='CollegeHoopedia independent roster; Sports Reference college record')])],ignore_index=True).sort_values(['season','pick'])
g=dict(id='glovedi01',full_name='Dion Glover',**{'class':'fr'},SEASON=1999,OVERALL_PICK=20,ORGANIZATION='Georgia Tech',is_active=False,all_star_count=0,championship_count=1,FIRST_SEASON_ID='1999-00',LAST_SEASON_ID='2004-05',FIRST_SEASON_PLAYER_AGE=21,LAST_SEASON_PLAYER_AGE=26,seasons_played=6,GP=294,GS=105,MIN=6132,PTS=2407)
d=pd.concat([d,pd.DataFrame([g])],ignore_index=True)
rows=[(2000,21,'ATL',30,1,446,195,False,False),(2001,22,'ATL',57,7,929,338,False,False),(2002,23,'ATL',55,25,1156,492,False,False),(2003,24,'ATL',76,42,1890,737,False,False),(2004,25,'TOR',69,30,1643,620,False,False),(2005,26,'SAS',7,0,68,25,True,False)]
s=pd.concat([s,pd.DataFrame([('glovedi01',*r) for r in rows],columns=s.columns)],ignore_index=True)
sources={
'Zach Randolph':('2000-01',None,'https://msuspartans.com/news/2001/6/27/Richardson_And_Randolph_Selected_In_The_First_Round_Of_The_NBA_Draft'),
'Tony Wroten':('2011-12',35,'https://www.nba.com/grizzlies/news/grizzlies_sign_tony_wroten-120713'),
'Noah Vonleh':('2013-14',30,'https://iuhoosiers.com/news/2014/6/26/Noah_Vonleh_Selected_By_Charlotte_In_First_Round_of_2014_NBA_Draft'),
'Zach LaVine':('2013-14',37,'https://www.usab.com/players/zach-lavine'),
'Marquese Chriss':('2015-16',34,'https://ak-static-int.nba.com/wp-content/uploads/sites/3/2017/09/Suns-Preseason-2017.pdf#page=26'),
'Malik Monk':('2016-17',None,'https://ukathletics.com/news/2017/06/22/594c7ec3e4b08a3cae0e4f46-131469304170199701/'),
'Tyrell Terry':('2019-20',31,'https://www.nba.com/news/stanford-tyrell-terry-declares-nba-draft'),
'Yves Missi':('2023-24',34,'https://cdn.nba.com/teams/uploads/sites/1610612740/2025/10/Pelicans-Media-Guide-2025-2026.pdf#page=63'),
'V.J. Edgecombe':('2024-25',33,'https://www.nba.com/sixers/news/vj-edgecombe-bio-career-stats-quick-facts'),
'Stephen Jackson':(None,0,'https://www.si.com/nba/2009/03/11/11nbas-best-preps-to-pros-players'),
'Ricky Ledo':(None,0,'https://friars.com/news/2013/6/28/Ricky_Ledo_Selected_In_The_Second_Round_Of_The_NBA_Draft'),
'Shaedon Sharpe':(None,0,'https://www.nba.com/news/blazers-guard-shaedon-sharpe-out-of-summer-league-with-shoulder-injury')}
audit=[]
for r in json.load(open(P/'college_evidence_combined.json')):
 name=r['player']; seasons=r.get('seasons',{}); url=r.get('url',''); method='Sports Reference individual college season totals'
 if name in sources:
  y,games,url=sources[name]; seasons={y:{'games':games}} if y else {};method='Official team/college record or documented zero games'
 n=len(seasons)
 audit.append(dict(draft_year=r['season'],source_pick=r['pick'],player=name,school=r['school'],seasons_with_games=n,season_details='; '.join(f"{y}: {v.get('games') if v.get('games') is not None else 'games not transcribed'}" for y,v in seasons.items()),eligibility='retain' if n==1 else 'exclude',method=method,source_url=url))
c=pd.DataFrame(audit);assert len(c)==280 and sum(c.eligibility=='retain')==275 and c.source_url.str.startswith('https').all()
save(c,'college_eligibility_audit.csv')
# Independent historical HS roster and no-appearance records.
h=read('hs_draftees.csv');h['source_url']='https://www.maxpreps.com/news/f7IGRdVkdku-QAXEcvA2BA/none-and-done-ranking-all-39-players-that-made-the-leap-from-high-school-to-the-nba.htm'
h['eligibility']='retain';save(h,'high_school_eligibility_audit.csv')
zero=pd.DataFrame([
('Ousmane Cisse',2001,46,'https://www.basketball-reference.com/players/c/cisseou01.html','https://stats.gleague.nba.com/player/2255/','MaxPreps lists no NBA games; official NBA G League lists draft pick 46; some lists count forfeited slot as 47'),
('Ricky Sánchez',2005,35,'https://www.basketball-reference.com/players/s/sanchri01.html',h.source_url.iloc[0],'No NBA regular-season games'),
('Tiny Gallon',2010,47,'https://www.basketball-reference.com/players/g/galloti01.html','https://soonersports.com/news/2010/6/24/208367239','No NBA regular-season games'),
('Thomas Sorber',2025,15,'https://www.nba.com/news/thunder-1st-round-pick-thomas-sorber-tears-acl-will-miss-rookie-season','https://www.si.com/nba/draft/newsfeed/okc-thunder-s-thomas-sorber-slated-for-unique-rookie-season-in-2026-27-01ktpmwqpfp9','No 2025–26 appearances; not eligible for fixed five-year window')],columns=['player','draft_year','pick','source_1','source_2','notes']);save(zero,'no_appearance_audit.csv')
# Replay frozen positive-playoff-appearance data for championship teams.
rr={r['year']:r for file in ['playoff_rosters.jsonl','playoff_rosters_retry.jsonl'] for r in map(json.loads,open(P/file))}
assert sorted(rr)==list(range(1994,2027)) and all(len(r['players'])>=12 for r in rr.values())
# NBA historical championship list, independently checked.
champ='HOU HOU CHI CHI CHI SAS LAL LAL LAL SAS DET SAS MIA SAS BOS LAL LAL DAL MIA MIA SAS GSW CLE GSW GSW TOR LAL MIL GSW DEN BOS OKC NYK'.split()
assert len(champ)==33 and all(rr[y]['code']==v for y,v in zip(range(1994,2027),champ))
assert (s.champion==s.apply(lambda x: rr[x.season]['code']==x.final_team,axis=1)).all()
name_map={norm(r.full_name):r.id for r in d.itertuples()}
# Inspect normalized roster matching; handle aliases explicitly (if any).
aliases={'louwilliams':'louiswilliams','henrywalker':'billwalker','jayrdavison':'jddavison'}
credit=[];roster=[]
for y,r in sorted(rr.items()):
 for name,gp in r['players'].items():
  k=norm(name); pid=name_map.get(k) or name_map.get(aliases.get(k,''))
  roster.append((y,r['code'],name,gp,r['url'],pid))
  if pid:credit.append((pid,y,r['code'],name,gp,r['url']))
cr=pd.DataFrame(credit,columns=['player_id','season','team','playoff_name','playoff_games','source_url'])
assert not cr[['player_id','season']].duplicated().any()
s=s.merge(cr[['player_id','season','playoff_games']],how='left',on=['player_id','season'])
s['playoff_champion']=s.playoff_games.notna();s['playoff_games']=s.playoff_games.fillna(0).astype(int)
assert s.playoff_champion.sum()==len(cr),'playoff credit without regular season row'
assert (s.loc[s.playoff_champion,'champion']).all()
exceptions=s[s.champion & ~s.playoff_champion].merge(d[['id','full_name']],left_on='player_id',right_on='id')
save(exceptions[['full_name','season','final_team','g','champion','playoff_champion']],'championship_proxy_only.csv')
save(cr,'championship_playoff_credits.csv');save(pd.DataFrame(roster,columns=['season','team','player','playoff_games','source_url','matched_candidate_id']),'championship_playoff_rosters.csv')
# Validate internal totals against career table; spot-check independent regular-season data.
for a,b in [('GP','g'),('GS','gs'),('MIN','mp'),('PTS','pts'),('championship_count','champion'),('all_star_count','all_star')]:
 v=s.groupby('player_id')[b].sum().reindex(d.id)
 assert (d[a].to_numpy()==v.to_numpy()).all(),a
assert (d.seasons_played.to_numpy()==s.groupby('player_id').season.nunique().reindex(d.id).to_numpy()).all()
sp=[]
for r in json.load(open(P/'nba_spot_records.json')):
 h=d[d.full_name==r['name']]
 if len(h)!=1:continue
 for v in r['records']:
  if v['season']>2026:continue
  t=s[(s.player_id==h.iloc[0].id)&(s.season==v['season'])]
  assert len(t)==1 and t.iloc[0].g==v['g'] and t.iloc[0].pts==v['pts']
  diff=t.iloc[0].mp-v['mp'];assert abs(diff)<=1
  sp.append(dict(player=r['name'],season=v['season'],games=v['g'],points=v['pts'],snapshot_minutes=t.iloc[0].mp,external_minutes=v['mp'],minutes_difference=diff,url=r['url']))
save(pd.DataFrame(sp),'regular_season_spot_checks.csv')
save(d,'draft_table.csv');save(s,'player_seasons.csv');save(f,'freshman_tags.csv')
print('INPUT AUDIT:',len(c),'college records;',len(h),'last spot lookup;',len(sp),'season spot checks;',len(cr),'playoff credits;',len(exceptions),'proxy-only')
print(exceptions[['full_name','season']].to_string(index=False))

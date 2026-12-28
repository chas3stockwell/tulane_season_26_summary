import pandas as pd, numpy as np
from pathlib import Path
from data_helpers import RAW, ROOT, cutoff_game_ids
O=str(ROOT)
pd.set_option('display.width',250); pd.set_option('display.max_columns',40); pd.set_option('display.max_rows',200)
tp=pd.read_parquet(f'{O}/tulane_2026_play_by_play.parquet')
sch=pd.read_csv(f'{O}/tulane_2026_schedule_results.csv')
w=sch.set_index('game_id').week
scr=tp[tp.is_scrimmage & tp.EPA.notna()].copy(); scr['week']=scr.game_id.map(w)
scr['game_label']=scr.game_id.map(sch.set_index('game_id').game_label)
scr['season_type']=scr.game_id.map(sch.set_index('game_id').season_type)
scr['analysis_week']=scr.game_id.map(sch.set_index('game_id').analysis_week)
# Interceptions and fumbles lost (not the pbp `turnover` flag, which also marks downs and missed field goals)
scr['giveaway']=((scr['int']==1)|scr.play_type.eq('Fumble Recovery (Opponent)')).astype(int)
o=scr[scr.offense_play=='Tulane'].copy(); de=scr[scr.defense_play=='Tulane'].copy()
# QB on dropbacks; for rushes use rusher when rusher is a QB
qbs=['Kadin Semonza','Zeon Chriss','Trace Johnson','Dagan Bruno','Brooks Moore']
def who(r):
    if r.play_family=='pass': return r.passer_resolved
    for q,short in [('Kadin Semonza','K.Semonza'),('Zeon Chriss','Z.Chriss'),('Trace Johnson','T.Johnson'),('Dagan Bruno','D.Bruno'),('Brooks Moore','B.Moore')]:
        if isinstance(r.rusher_player_name,str) and r.rusher_player_name.startswith(short): return q
    return None
o['qb']=o.apply(who,axis=1)
print(o.groupby(['qb','play_family']).size().unstack())
def s(g):
    p=g[g.play_family=='pass']; r=g[g.play_family=='rush']
    return pd.Series(dict(plays=len(g), epa=g.EPA.mean(), sr=g.success.mean(), dropbacks=len(p), pass_epa=p.EPA.mean(), pass_sr=p.success.mean(), qb_rush=len(r), qb_rush_epa=r.EPA.mean(), sacks=int((g.sack==1).sum()), turnovers=int(g.giveaway.sum()), explosive=g.explosive.mean(), ypp=g.yards_gained.mean()))
qs=o[o.qb.notna()].groupby('qb').apply(s, include_groups=False).sort_values('plays',ascending=False)
print(qs.round(3).to_string())
print(o[o.qb.notna()].groupby(['qb','game_label']).apply(s, include_groups=False).round(3).to_string())
# era split: weeks 1-6 Semonza era, 7-13 Johnson era; team offense
era_by_game = pd.Series(np.where(scr.analysis_week > 6, 'Weeks 7–13 plus Bowl (Johnson primary)',
                                 'Weeks 1–6 (Semonza primary)'), index=scr.index)
o['era']=era_by_game.loc[o.index]
de['era']=era_by_game.loc[de.index]
def t(g):
    return pd.Series(dict(plays=len(g),epa=g.EPA.mean(),sr=g.success.mean(),pass_rate=(g.play_family=='pass').mean(),pass_epa=g[g.play_family=='pass'].EPA.mean(),rush_epa=g[g.play_family=='rush'].EPA.mean(),explosive=g.explosive.mean(),to_rate=g.giveaway.mean()))
print('OFF by era'); print(o.groupby('era').apply(t,include_groups=False).round(3).to_string())
print('DEF by era'); print(de.groupby('era').apply(t,include_groups=False).round(3).to_string())
qs.round(4).to_csv(f'{O}/tulane_2026_qb_splits.csv')
# situational
def sit(g,label):
    rows=[]
    for name,m in [('all',g.index==g.index),('early downs (1-2)',g.down<=2),('3rd down',g.down==3),('3rd & 7+',(g.down==3)&(g.distance>=7)),('4th down',g.down==4),('red zone (opp 20)',g.yards_to_goal<=20),('goal-to-go',g.Goal_To_Go==1 if 'Goal_To_Go' in g else g.yards_to_goal<=g.distance)]:
        x=g[m]; rows.append(dict(side=label,situation=name,plays=len(x),epa=x.EPA.mean(),sr=x.success.mean(),pass_rate=(x.play_family=='pass').mean(),explosive=x.explosive.mean()))
    return rows
rows=sit(o,'offense')+sit(de,'defense')
sit_df=pd.DataFrame(rows)
# FBS baseline situational
d=pd.read_parquet(RAW/'cfbfastR_cfb_pbp_play_by_play_2026.parquet', columns=[
    'game_id','home_team_division','away_team_division','home_team_id','away_team_id',
    'home','away','rush','pass','EPA','yards_gained','success','turnover','yards_to_goal',
    'down','distance','sack','offense_play','defense_play','Goal_To_Go','period',
])
d=d[d.game_id.isin(cutoff_game_ids())].copy()
fbs_ids=set(d.loc[d.home_team_division=='fbs','home_team_id'])|set(d.loc[d.away_team_division=='fbs','away_team_id'])
fbs=set(d.loc[d.home_team_id.isin(fbs_ids),'home'])|set(d.loc[d.away_team_id.isin(fbs_ids),'away'])
d=d[((d.rush==1)|(d['pass']==1))&d.EPA.notna()&d.offense_play.isin(fbs)&d.defense_play.isin(fbs)].copy()
d['play_family']=np.where(d.rush==1,'rush','pass'); d['explosive']=np.where(d.rush==1,d.yards_gained>=10,d.yards_gained>=20)
fb=pd.DataFrame(sit(d,'fbs_avg'))
sit_df=sit_df.merge(fb[['situation','epa','sr']].rename(columns={'epa':'fbs_epa','sr':'fbs_sr'}),on='situation')
print(sit_df.round(3).to_string(index=False))
sit_df.round(4).to_csv(f'{O}/tulane_2026_situational_splits.csv',index=False)
# halves / quarters
print('OFF by period'); print(o.groupby('period').apply(t,include_groups=False).round(3))
print('DEF by period'); print(de.groupby('period').apply(t,include_groups=False).round(3))
print('OFF home/away'); o['site']=o.game_id.map(sch.set_index('game_id').site); print(o.groupby('site').apply(t,include_groups=False).round(3))

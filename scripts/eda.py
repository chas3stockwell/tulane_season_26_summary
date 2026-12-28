import pandas as pd, numpy as np
from pathlib import Path
from data_helpers import RAW, ROOT, cutoff_game_ids

O=str(ROOT); R=str(RAW)
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
d=pd.read_parquet(f'{R}/cfbfastR_cfb_pbp_play_by_play_2026.parquet', columns=[
    'game_id','home_team_division','away_team_division','home_team_id','away_team_id',
    'home','away','rush','pass','EPA','yards_gained','success','turnover','yards_to_goal',
    'down','sack','offense_play','defense_play',
])
cutoff_ids=cutoff_game_ids()
d=d[d.game_id.isin(cutoff_ids)].copy()
fbs_ids=set(d.loc[d.home_team_division=='fbs','home_team_id'])|set(d.loc[d.away_team_division=='fbs','away_team_id'])
fbs=set(d.loc[d.home_team_id.isin(fbs_ids),'home'])|set(d.loc[d.away_team_id.isin(fbs_ids),'away'])
d=d[(d.rush==1)|(d['pass']==1)].copy()
d=d[d.EPA.notna()]
d['fam']=np.where(d.rush==1,'rush','pass')
d['explosive']=np.where(d.rush==1,d.yards_gained>=10,d.yards_gained>=20)
d['off_fbs']=d.offense_play.isin(fbs); d['def_fbs']=d.defense_play.isin(fbs)
# garbage time filter: |score diff| > 28 in Q4 or > 38 in Q3 (common cfb convention-ish); we report unfiltered primary
def agg(g):
    out={'plays':len(g),'epa_play':g.EPA.mean(),'success_rate':g.success.mean(),'explosive_rate':g.explosive.mean(),'yards_play':g.yards_gained.mean(),'turnover_rate':g.turnover.mean()}
    for f in ['pass','rush']:
        gg=g[g.fam==f]; out[f'{f}_plays']=len(gg); out[f'{f}_epa']=gg.EPA.mean(); out[f'{f}_sr']=gg.success.mean(); out[f'{f}_explosive']=gg.explosive.mean()
    rz=g[g.yards_to_goal<=20]; out['rz_plays']=len(rz); out['rz_epa']=rz.EPA.mean(); out['rz_sr']=rz.success.mean()
    t3=g[g.down==3]; out['third_plays']=len(t3); out['third_sr']=t3.success.mean()
    ed=g[g.down<=2]; out['early_sr']=ed.success.mean(); out['early_epa']=ed.EPA.mean()
    out['sack_rate_dropback']=(g.sack==1).sum()/max((g['pass']==1).sum(),1)
    return pd.Series(out)
# Offense: FBS offense vs FBS defense
off=d[d.off_fbs & d.def_fbs].groupby('offense_play').apply(agg, include_groups=False)
df_=d[d.def_fbs & d.off_fbs].groupby('defense_play').apply(agg, include_groups=False)
off=off.add_prefix('off_'); df_=df_.add_prefix('def_')
T=off.join(df_,how='outer')
T['net_epa_play']=T.off_epa_play-T.def_epa_play
for c in T.columns:
    if c.endswith('_plays') or c in ('off_plays','def_plays'): continue
    hib = c.startswith('def_') and not any(k in c for k in ['turnover','sack'])  # defense: lower allowed is better, except takeaways & sacks
    if c.startswith('def_') and any(k in c for k in ['turnover_rate','sack_rate']): hib=False
    if c.startswith('off_') and c.endswith('turnover_rate'): hib=True
    T[c+'_rank']=T[c].rank(ascending=hib, method='min')
T['n_fbs']=len(T)
T.index.name='team'
T.reset_index().to_csv(f'{O}/fbs_2026_efficiency_ranks_fbs_vs_fbs.csv',index=False)
print('FBS teams', len(T))
cols=['off_plays','off_epa_play','off_epa_play_rank','off_success_rate','off_success_rate_rank','off_pass_epa','off_pass_epa_rank','off_rush_epa','off_rush_epa_rank','off_explosive_rate','off_explosive_rate_rank','off_turnover_rate','off_turnover_rate_rank','off_rz_sr','off_rz_sr_rank','off_third_sr','off_third_sr_rank','off_early_epa','off_early_epa_rank','off_sack_rate_dropback','off_sack_rate_dropback_rank',
'def_epa_play','def_epa_play_rank','def_success_rate','def_success_rate_rank','def_pass_epa','def_pass_epa_rank','def_rush_epa','def_rush_epa_rank','def_explosive_rate','def_explosive_rate_rank','def_turnover_rate','def_turnover_rate_rank','def_rz_sr','def_rz_sr_rank','def_third_sr','def_third_sr_rank','def_sack_rate_dropback','def_sack_rate_dropback_rank','net_epa_play','net_epa_play_rank']
print(T.loc['Tulane',cols].round(3).to_string())
print('FBS median off epa', T.off_epa_play.median().round(3), 'def', T.def_epa_play.median().round(3))

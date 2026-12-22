import pandas as pd, numpy as np
from pathlib import Path
O=str(Path(__file__).resolve().parents[1])
pd.set_option('display.width',250); pd.set_option('display.max_columns',40); pd.set_option('display.max_rows',200)
sch=pd.read_csv(f'{O}/tulane_2026_schedule_results.csv')
tp=pd.read_parquet(f'{O}/tulane_2026_play_by_play.parquet')
tb=pd.read_csv(f'{O}/tulane_2026_team_box.csv')
# Official turnovers. The pbp `turnover` flag also marks turnovers on downs and missed field goals.
give=tb[tb.team_id==2655].set_index('game_id').turnovers; take=tb[tb.team_id!=2655].set_index('game_id').turnovers
scr=tp[tp.is_scrimmage & tp.EPA.notna()].copy()
o=scr[scr.offense_play=='Tulane']; de=scr[scr.defense_play=='Tulane']
rows=[]
for gid,g in sch.groupby('game_id',sort=False):
    oo=o[o.game_id==gid]; dd=de[de.game_id==gid]
    rows.append(dict(game_id=gid, off_plays=len(oo), off_epa=oo.EPA.mean(), off_sr=oo.success.mean(), off_pass_epa=oo[oo.play_family=='pass'].EPA.mean(), off_rush_epa=oo[oo.play_family=='rush'].EPA.mean(), pass_rate=(oo.play_family=='pass').mean(),
      def_plays=len(dd), def_epa=dd.EPA.mean(), def_sr=dd.success.mean(), def_pass_epa=dd[dd.play_family=='pass'].EPA.mean(), def_rush_epa=dd[dd.play_family=='rush'].EPA.mean(), opp_pass_rate=(dd.play_family=='pass').mean(),
      off_turnovers=int(give[gid]), def_takeaways=int(take[gid]), off_explosive=oo.explosive.mean(), def_explosive=dd.explosive.mean()))
g=pd.DataFrame(rows); g['net_epa']=g.off_epa-g.def_epa
gg=sch.merge(g,on='game_id')
gg.to_csv(f'{O}/tulane_2026_game_by_game_summary.csv',index=False)
print(gg[['week','game_date_ct','opponent','site','conference_competition','tulane_score','opp_score','result','tulane_spread','ats_result','off_plays','off_epa','off_sr','off_pass_epa','off_rush_epa','pass_rate','def_plays','def_epa','def_sr','def_pass_epa','def_rush_epa','net_epa','off_turnovers','def_takeaways']].round(3).to_string(index=False))
print('record', gg.result.value_counts().to_dict(), 'ATS', gg.ats_result.value_counts().to_dict())
print('PF',gg.tulane_score.sum(),'PA',gg.opp_score.sum())
print('corr net_epa vs margin', gg.net_epa.corr(gg.tulane_margin).round(3))
print('season off epa', o.EPA.mean(), 'def epa', de.EPA.mean(), 'all-opp')
# garbage time excluded: exclude plays in 4th quarter with |diff|>16 or 2nd half? use common: exclude when wp_before <0.05 or >0.95

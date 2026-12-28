import pandas as pd, numpy as np, re
from pathlib import Path
from data_helpers import RAW, ROOT, completed_schedule

O=str(ROOT); R=str(RAW)
TID='2655'
s=completed_schedule()
ts=s[(s.home_id.astype(str)==TID)|(s.away_id.astype(str)==TID)].copy()
gids=set(ts.game_id)
ts['tulane_home']=ts.home_id.astype(str)==TID
ts['opponent']=np.where(ts.tulane_home, ts.away_team, ts.home_team)
ts['opponent_id']=np.where(ts.tulane_home, ts.away_id, ts.home_id)
ts['site']=np.where(ts.neutral_site,'neutral',np.where(ts.tulane_home,'home','away'))
ts['tulane_score']=np.where(ts.tulane_home, ts.home_score, ts.away_score)
ts['opp_score']=np.where(ts.tulane_home, ts.away_score, ts.home_score)
ts['result']=np.where(ts.tulane_score>ts.opp_score,'W','L')
ts['game_date_utc']=pd.to_datetime(ts.game_date, utc=True)
ts['game_date_ct']=ts.game_date_utc.dt.tz_convert('America/Chicago').dt.strftime('%Y-%m-%d %H:%M CT')
ts['game_label']=np.where(ts.season_type.eq(3),'Bowl','Week '+ts.week.astype(str))
ts['analysis_week']=np.where(ts.season_type.eq(3),14,ts.week)
b=pd.read_parquet(f'{R}/espn_cfb_betting_betting_2026.parquet')
ts=ts.merge(b[['game_id','home_team_spread','over_under','odds_source']],on='game_id',how='left')
ts['tulane_spread']=np.where(ts.tulane_home, ts.home_team_spread, -ts.home_team_spread)
ts['tulane_margin']=ts.tulane_score-ts.opp_score
ts['ats_margin']=ts.tulane_margin+ts.tulane_spread  # >0 covered
ts['ats_result']=np.where(ts.ats_margin>0,'cover',np.where(ts.ats_margin<0,'no cover','push'))
ts['total_points']=ts.tulane_score+ts.opp_score
ts=ts.sort_values('game_date_utc')
keep=['game_id','season','week','season_type','game_label','analysis_week','game_date_utc','game_date_ct','opponent','opponent_id','site','neutral_site','conference_competition','venue','attendance','tulane_score','opp_score','tulane_margin','result','home_team','away_team','home_score','away_score','tulane_spread','over_under','ats_margin','ats_result','total_points','odds_source','status']
ts[keep].to_csv(f'{O}/tulane_2026_schedule_results.csv',index=False)

# PBP
pbp_path=f'{R}/cfbfastR_cfb_pbp_play_by_play_2026.parquet'
meta=pd.read_parquet(pbp_path,columns=['home_team_division','away_team_division','home_team_id','away_team_id','home','away'])
fbs_ids=set(meta.loc[meta.home_team_division=='fbs','home_team_id'])|set(meta.loc[meta.away_team_division=='fbs','away_team_id'])
name2id={}
for _,r in meta[['home','home_team_id']].drop_duplicates().iterrows(): name2id[r.home]=r.home_team_id
for _,r in meta[['away','away_team_id']].drop_duplicates().iterrows(): name2id[r.away]=r.away_team_id
del meta

def qb(row):
    txt=row.play_text if isinstance(row.play_text,str) else ''
    for c in ['completion_player','incompletion_player','interception_thrown_player','sack_taken_player']:
        v=row.get(c)
        if isinstance(v,str) and v: return v
    return None

def add_qb(df, rosters):
    df=df.copy()
    df['passer_resolved']=df.apply(qb,axis=1)
    # fallback: parse '#NN F.Last' before pass/sacked from play text and map via roster
    ros=rosters.copy()
    ros['key']=ros.jersey.astype(str).str.replace(r'\.0$','',regex=True)+'|'+ros.last_name.astype(str).str.lower()
    need=df['passer_resolved'].isna() & ((df['pass']==1)|(df.sack==1))
    pat=re.compile(r'#(\d+)\s+([A-Z])\.\s*([A-Za-z\'\-\. ]+?)\s+(?:pass|sacked|rush)')
    filled=0
    for i in df.index[need]:
        t=df.at[i,'play_text']
        if not isinstance(t,str): continue
        m=pat.search(t)
        if not m: continue
        team = df.at[i,'offense_play']
        tid=name2id.get(team)
        cand=ros[(ros.team_id.astype(str)==str(tid)) & (ros.jersey.astype(str).str.replace(r'\.0$','',regex=True)==m.group(1))]
        last=m.group(3).strip().lower()
        cand2=cand[cand.last_name.astype(str).str.lower().apply(lambda L: last.startswith(L) or L.startswith(last))]
        if len(cand2)>=1:
            df.at[i,'passer_resolved']=cand2.full_name.iloc[0]; filled+=1
        elif len(cand)==1:
            df.at[i,'passer_resolved']=cand.full_name.iloc[0]; filled+=1
    return df, filled

rosters=pd.read_parquet(f'{R}/espn_cfb_rosters_cfb_rosters_2026.parquet')
tp=pd.read_parquet(pbp_path,filters=[('game_id','in',list(gids))])
tp,filled=add_qb(tp, rosters)
game_context=ts.set_index('game_id')
tp['game_label']=tp.game_id.map(game_context.game_label)
tp['analysis_week']=tp.game_id.map(game_context.analysis_week)
print('qb fallback filled', filled)
tp['is_scrimmage']=(tp.rush==1)|(tp['pass']==1)
tp['play_family']=np.where(tp.rush==1,'rush',np.where(tp['pass']==1,'pass','other'))
tp['offense_is_tulane']=tp.offense_play=='Tulane'
tp['tulane_side']=np.where(tp.offense_is_tulane,'offense',np.where(tp.offense_play.notna(),'defense','none'))
# explosive: rush >=10 yds, pass >=20 yds (gain on the play, from offense perspective)
tp['explosive']=np.where(tp.is_scrimmage, np.where(tp.rush==1, tp.yards_gained>=10, tp.yards_gained>=20), np.nan)
front=['game_id','week','season_type','game_label','analysis_week','start_date','home','away','pos_team','def_pos_team','offense_play','defense_play','tulane_side','period','clock_minutes','clock_seconds','half','drive_id','drive_number','drive_play_number','play_type','play_family','is_scrimmage','down','distance','yards_to_goal','yards_gained','EPA','ep_before','ep_after','wpa','wp_before','wp_after','success','explosive','rz_play','scoring_opp','turnover','spread','formatted_spread','over_under','pos_team_score','def_pos_team_score','passer_resolved','rusher_player_name','rush_player','reception_player','completion_player','incompletion_player','target_player','interception_thrown_player','sack_taken_player','sack_player','drive_result','play_text']
front=[c for c in front if c in tp.columns]
tp=tp[front+[c for c in tp.columns if c not in front]]
tp.to_parquet(f'{O}/tulane_2026_play_by_play.parquet',index=False)
tp.to_csv(f'{O}/tulane_2026_play_by_play.csv',index=False)
scr=tp[tp.is_scrimmage]
scr.to_csv(f'{O}/tulane_2026_scrimmage_plays.csv',index=False)

# drives (ESPN) all drives in Tulane games
dr=pd.read_parquet(f'{R}/espn_cfb_drives_drives_2026.parquet')
td=dr[dr.game_id.isin(gids)].copy()
id2name={}
for _,r in s.iterrows(): id2name[str(r.home_id)]=r.home_team; id2name[str(r.away_id)]=r.away_team
td['team']=td.team_id.astype('Int64').astype(str).map(id2name)
td['is_tulane_offense']=td.team_id.astype('Int64').astype(str)==TID
td=td.merge(ts[['game_id','week','season_type','game_label','analysis_week','game_date_utc','opponent']],on='game_id',how='left').sort_values(['game_date_utc','drive_id'])
td.to_csv(f'{O}/tulane_2026_drives.csv',index=False)

tb=pd.read_parquet(f'{R}/espn_cfb_team_box_team_box_2026.parquet')
ttb=tb[tb.game_id.isin(gids)].merge(ts[['game_id','week','season_type','game_label','analysis_week','game_date_utc','opponent']],on='game_id',how='left').sort_values(['game_date_utc','home_away'])
ttb.to_csv(f'{O}/tulane_2026_team_box.csv',index=False)
pb=pd.read_parquet(f'{R}/espn_cfb_player_box_player_box_2026.parquet')
tpb=pb[pb.game_id.isin(gids)].copy()
tpb['team']=tpb.team_id.astype(str).map(id2name)
tpb['is_tulane']=tpb.team_id.astype(str)==TID
tpb=tpb.merge(ts[['game_id','week','season_type','game_label','analysis_week','game_date_utc','opponent']],on='game_id',how='left').sort_values(['game_date_utc','team','category','athlete_name'])
tpb.to_csv(f'{O}/tulane_2026_player_box.csv',index=False)
tr=rosters[rosters.team_id.astype(str)==TID]
tr.to_csv(f'{O}/tulane_2026_roster.csv',index=False)
adv=pd.read_parquet(f'{R}/espn_cfb_adv_team_adv_team_2026.parquet')
tadv=adv[adv.game_id.isin(gids)].merge(ts[['game_id','week','season_type','game_label','analysis_week','game_date_utc','opponent']],on='game_id',how='left').sort_values(['game_date_utc'])
tadv.to_csv(f'{O}/tulane_2026_games_adv_team_stats.csv',index=False)

# FBS context files
rat=pd.read_parquet(f'{R}/cfb_ratings_cfb_ratings_2026.parquet')
tal=pd.read_parquet(f'{R}/cfb_team_talent_cfb_team_talent_2026.parquet')
summ=pd.read_parquet(f'{R}/espn_cfb_team_summaries_cfb_team_summaries_2026.parquet')
id2short={str(k):v for k,v in name2id.items()}
rat['team']=rat.team_id.astype(str).map({v:k for k,v in name2id.items()})
rat.to_csv(f'{O}/fbs_2026_ratings_adj_epa.csv',index=False)
tal.to_csv(f'{O}/fbs_2026_team_talent.csv',index=False)
summ.to_parquet(f'{O}/fbs_2026_team_summaries.parquet',index=False)
for src,dst in [('cfb_returning_production_cfb_returning_production_2026','fbs_2026_returning_production'),
                ('cfb_team_portal_cfb_team_portal_2026','fbs_2026_team_portal')]:
    pd.read_parquet(f'{R}/{src}.parquet').to_csv(f'{O}/{dst}.csv',index=False)
fpi=pd.read_parquet(f'{R}/espn_cfb_power_index_power_index_2026.parquet')
fpi[fpi.game_id.isin(s.game_id)].to_csv(f'{O}/fbs_2026_espn_power_index_by_game.csv',index=False)
print('done', len(tp), len(scr))

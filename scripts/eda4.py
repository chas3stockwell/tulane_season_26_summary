"""FBS-wide context for the notebook's Section 9: play-calling, quarters, comebacks, kicking, bowl projection."""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from data_helpers import RAW, cutoff_game_ids, completed_schedule

ROOT = Path(__file__).resolve().parents[1]
TULANE, WYOMING = 2655, 2751

d = pd.read_parquet(RAW / "cfbfastR_cfb_pbp_play_by_play_2026.parquet", columns=[
    'game_id','home_team_division','away_team_division','home_team_id','away_team_id',
    'home','away','rush','pass','EPA','yards_gained','success','turnover','yards_to_goal',
    'down','distance','sack','offense_play','defense_play','wp_before','period','play_type',
    'home_wp_before','away_wp_before',
])
cutoff_ids = cutoff_game_ids()
d = d[d.game_id.isin(cutoff_ids)].copy()
fbs_ids = set(d.loc[d.home_team_division == "fbs", "home_team_id"]) | set(d.loc[d.away_team_division == "fbs", "away_team_id"])
fbs = set(d.loc[d.home_team_id.isin(fbs_ids), "home"]) | set(d.loc[d.away_team_id.isin(fbs_ids), "away"])
c = d[((d.rush == 1) | (d["pass"] == 1)) & d.EPA.notna() & d.offense_play.isin(fbs) & d.defense_play.isin(fbs)].copy()
c["success"] = c.success.astype(float)

rows = []
def add(section, metric, s, low_is_good=False):
    s = s.dropna()
    rows.append({"section": section, "metric": metric, "tulane": s["Tulane"], "fbs_median": s.median(),
                 "rank": int(s.rank(ascending=low_is_good, method="min")["Tulane"]), "teams": len(s)})

# 1. Net EPA/play, and the same after dropping EVERY team's worst game (a fair test of the Tulsa blowout)
g = pd.concat([c.groupby(["offense_play", "game_id"]).EPA.agg(os="sum", on="size").rename_axis(["team", "game_id"]),
               c.groupby(["defense_play", "game_id"]).EPA.agg(ds="sum", dn="size").rename_axis(["team", "game_id"])], axis=1)
g["net"] = g.os / g.on - g.ds / g.dn
net = lambda x: x.os.sum() / x.on.sum() - x.ds.sum() / x.dn.sum()
add("robustness", "Net EPA/play", g.groupby("team").apply(net))
add("robustness", "Net EPA/play, each team's worst game dropped", g.groupby("team").apply(lambda x: net(x.drop(x.net.idxmin()))))
k = c[c.wp_before.between(0.05, 0.95)]
add("robustness", "Net EPA/play, garbage time dropped", k.groupby("offense_play").EPA.mean() - k.groupby("defense_play").EPA.mean())

# 2. First-and-10 play-calling
f = c[(c.down == 1) & (c.distance == 10)]
run, pas = f[f.rush == 1], f[f.rush != 1]
add("first_and_10", "Run EPA/play", run.groupby("offense_play").EPA.mean())
add("first_and_10", "Pass EPA/play", pas.groupby("offense_play").EPA.mean())
add("first_and_10", "Run success rate", run.groupby("offense_play").success.mean())
add("first_and_10", "Pass success rate", pas.groupby("offense_play").success.mean())
add("first_and_10", "Run share of plays", f.groupby("offense_play").rush.mean())

# 3. Offense by quarter
for q in (1, 2, 3, 4):
    add("quarter", f"Q{q}", c[c.period == q].groupby("offense_play").EPA.mean())

# 4. Field goals, raw and versus the make rate expected from distance
fg = d[d.play_type.isin(["Field Goal Good", "Field Goal Missed", "Blocked Field Goal"]) & d.offense_play.isin(fbs)].copy()
fg["ok"], fg["dist"] = (fg.play_type == "Field Goal Good").astype(int), fg.yards_to_goal + 18
fg["xp"] = smf.logit("ok ~ dist + I(dist**2)", fg).fit(disp=0).predict(fg)
add("field_goals", "Field goal %", fg.groupby("offense_play").ok.mean())
add("field_goals", "Makes above expected (distance-adjusted)", (fg.ok - fg.xp).groupby(fg.offense_play).sum())
pd.DataFrame(rows).round(4).to_csv(ROOT / "tulane_2026_fbs_context.csv", index=False)

# 5. Lowest in-game win probability in every win, for every FBS team
s = completed_schedule().astype({"home_id": int, "away_id": int})
s["margin"] = s.home_score - s.away_score
res = pd.concat([s[["game_id", "home_id", "margin"]].rename(columns={"home_id": "team_id"}),
                 s[["game_id", "away_id", "margin"]].rename(columns={"away_id": "team_id"}).assign(margin=lambda x: -x.margin)])
lows = pd.concat([d.groupby(["game_id", f"{h}_team_id"])[f"{h}_wp_before"].min().rename("low_wp").rename_axis(["game_id", "team_id"])
                  for h in ("home", "away")]).reset_index().astype({"team_id": int})
w = res[res.margin > 0].merge(lows, on=["game_id", "team_id"])
w = w[w.team_id.isin({int(i) for i in fbs_ids})]
names = pd.read_csv(ROOT / "fbs_2026_ratings_adj_epa.csv").set_index("team_id")
cb = w.groupby("team_id").agg(wins=("low_wp", "size"), wins_from_25_or_lower=("low_wp", lambda v: int((v <= 0.25).sum())),
                              highest_low_wp=("low_wp", "max")).reset_index()
cb.insert(1, "team", cb.team_id.map(names.team))
cb.round(4).to_csv(ROOT / "fbs_2026_comeback_wins.csv", index=False)

# 6. Score the pregame bowl projection against the completed New Mexico Bowl.
bowl = pd.read_csv(ROOT / "tulane_2026_bowl_projection.csv")
bowl_game = s[((s.home_id == TULANE) & (s.away_id == WYOMING)) |
              ((s.home_id == WYOMING) & (s.away_id == TULANE))]
if len(bowl_game) != 1:
    raise ValueError(f"Expected one completed Tulane-Wyoming game by the cutoff; found {len(bowl_game)}")
game = bowl_game.iloc[0]
tulane_home = game.home_id == TULANE
bowl["actual_score"] = game.home_score if tulane_home else game.away_score
bowl["opponent_score"] = game.away_score if tulane_home else game.home_score
bowl["actual_margin"] = bowl.actual_score - bowl.opponent_score
bowl["actual_result"] = np.where(bowl.actual_margin > 0, "W", "L")
schedule = pd.read_csv(ROOT / "tulane_2026_schedule_results.csv")
result = schedule.loc[schedule.game_id == game.game_id].iloc[0]
bowl["tulane_spread"] = result.tulane_spread
bowl["ats_result"] = result.ats_result
plays = d[(d.game_id == game.game_id) & ((d.rush == 1) | (d["pass"] == 1)) & d.EPA.notna()]
bowl["offense_epa_per_play"] = plays.loc[plays.offense_play == "Tulane", "EPA"].mean()
bowl["defense_epa_allowed_per_play"] = plays.loc[plays.defense_play == "Tulane", "EPA"].mean()
bowl.to_csv(ROOT / "tulane_2026_bowl_projection.csv", index=False)

# Tulane Green Wave Football: 2026 Season Analysis

A data science look at Tulane's 2026 season through the New Mexico Bowl. Tulane finished **6–7** (4–4 in the American Conference), was outscored **372–288**, and went **5–8 ATS** and **5–2 in one-score games**. The analysis covers all 12 regular-season games plus the Dec 24, 2026 New Mexico Bowl loss to Wyoming (34–26).

**Start here:** [`tulane_2026_football_eda.ipynb`](tulane_2026_football_eda.ipynb). It is already executed, so every table and chart shows up in GitHub's notebook viewer.

## What the notebook covers

| Section | Contents |
|---|---|
| 1. Overview & Data Setup | Data inventory, metric definitions, and known data quirks |
| 2. Season Trajectory | Game-by-game results, score margin vs. net EPA/play (r ≈ 0.90), one-score record, FBS efficiency map |
| 3. Angle 1: Expected Wins vs. Actual 6–7 | Expected wins from closing spreads, ESPN FPI, net EPA/play and Pythagorean points; Poisson-binomial tail probabilities; win-probability paths and high-leverage WPA; turnover variance |
| 4. Angle 2: Opponent-Adjusted QB Impact | Kadin Semonza vs. Trace Johnson: play-level EPA regressions and a success logit with opponent defense, down, distance, field position and play-type controls, game-clustered standard errors; whole-game permutation test; opponent-context check; efficiency vs. turnover tradeoff |
| 5. Angle 3: The Boom-or-Bust Offense | Yards/play vs. success rate, situational splits, pass/rush splits, drive outcomes from ESPN drives, and drive-level models linking early-down success, explosive plays and red-zone trips to points |
| 6. Angle 4: Defensive Failure Modes | Third-down conversions allowed by distance and play type (logit), explosive plays allowed by down and play type (logit), opponent red-zone volume, opponent-strength checks |
| 7. Roster Context & Next Modeling Steps | Talent composite, returning production, transfer portal balance, and ideas for follow-up models |
| 8. Critique Follow-ups | Team-offense/QB EPA reconciliation and shift-share; special teams, penalties and field position; player-box totals and roster match; QB/expected-wins sensitivity; drive-points prediction with game-grouped cross-validation |
| 9. Angle 5: Tulane vs. All of FBS | First-and-10 play-calling, offense by quarter, comeback wins, field goals, ranking robustness, and the New Mexico Bowl result |

## Key findings

- **Record vs. efficiency:** 6–7, outscored 372–288, **5–8 ATS**, **5–2 in one-score games**, and a −9 turnover margin (23 giveaways, 14 takeaways).
- **Efficiency:** net EPA/play is **−0.089 (106th of 138 FBS teams)** in the refreshed FBS-vs-FBS build. That differs from the published Medium refresh's −0.091 (107th); see the data note below.
- **Expected wins:** 5.60 from closing spreads (σ = 13.26 fitted on 943 completed games through Dec 24), 6.55 from ESPN FPI, 5.11 from net EPA/play, and 4.59 from Pythagorean points. FPI's recomputed value is 6.55 versus the published 6.56.
- **QB change:** the opponent-adjusted Johnson-minus-Semonza estimate is **+0.244 EPA/play** (whole-week permutation p = 0.127); this is observational and not a causal QB effect.
- **New Mexico Bowl:** pregame projection was Tulane −0.4 points (49% win probability); Tulane lost 26–34 as a +1.5 underdog and did not cover. Bowl offense averaged **+0.146 EPA/play**; defense allowed **+0.168 EPA/play**.
- **FBS comparison:** 83rd in offense EPA/play (+0.012), 123rd in success rate (36.8%), 129th in early-down success (35.8%), and 106th in early-down EPA/play (−0.023). FBS-wide metrics use games completed by Dec 24.
- **Ranking robustness:** net EPA is 98th after dropping every team's worst game and 105th without garbage time in this recomputation.
- **Known limitation:** the opponent-adjusted ratings are full-season values and leak future information when used as earlier-game opponent context.
- **Roster:** 76th in talent composite, 18% returning offensive production, and 20 transfers in vs. 26 out.
- **Follow-up robustness:** the bowl is counted with the Weeks 7–13 Trace Johnson era. QB estimates remain observational; the notebook reports the exact sample and sensitivity analyses.
- **Player-box coverage:** 98.6% of Tulane player-season rows matched the roster by athlete ID; the leading player's share was 64.9% of passing attempts, 28.9% of rushing attempts, and 23.5% of receptions among threshold-eligible players.

## Data

All data comes from public [SportsDataverse](https://github.com/orgs/sportsdataverse/repositories) release files (cfbfastR play-by-play and ESPN schedules, box scores, drives, betting lines and FPI). No API key is needed. Raw files were downloaded on **Dec 28, 2026**; completed-game and FBS context coverage is cut off after **Dec 24, 2026**.

| File | Description |
|---|---|
| `tulane_2026_schedule_results.csv` | Schedule, scores, closing spreads/totals, ATS results |
| `tulane_2026_play_by_play.parquet` / `.csv` | Every play in Tulane's games (EPA, win probability, success, `passer_resolved`) |
| `tulane_2026_scrimmage_plays.csv` | Scrimmage plays only |
| `tulane_2026_drives.csv` | ESPN drive results for both teams |
| `tulane_2026_team_box.csv`, `tulane_2026_player_box.csv` | ESPN team and player box scores |
| `tulane_2026_roster.csv` | Tulane roster with class year |
| `tulane_2026_game_by_game_summary.csv`, `tulane_2026_qb_splits.csv`, `tulane_2026_situational_splits.csv` | Pre-built summaries (the situational table includes FBS baselines) |
| `tulane_2026_games_adv_team_stats.csv` | ESPN advanced team stats by game |
| `fbs_2026_efficiency_ranks_fbs_vs_fbs.csv` | FBS-wide efficiency metrics and ranks (138 teams) |
| `fbs_2026_ratings_adj_epa.csv` | Opponent-adjusted EPA ratings |
| `fbs_2026_espn_power_index_by_game.csv` | ESPN FPI game projections |
| `fbs_2026_team_talent.csv`, `fbs_2026_returning_production.csv`, `fbs_2026_team_portal.csv` | Roster context |
| `tulane_2026_fbs_context.csv` | Tulane vs. FBS median and rank for the Section 9 metrics |
| `fbs_2026_comeback_wins.csv` | Lowest in-game win probability in each FBS team's wins |
| `tulane_2026_bowl_projection.csv` | Rating-based New Mexico Bowl projection |
| `fbs_2026_team_summaries.parquet` | ESPN team summaries (extra context) |

### Definitions and data quirks

- **Scrimmage play:** a rush or pass (sacks count as passes). **Success:** the cfbfastR definition. **Explosive:** a run of 10+ yards or a pass of 20+ yards.
- **Garbage time:** the QB sensitivity flag is exactly `wp_before < 0.05 or wp_before > 0.95` (strict inequalities, using the play-by-play value as stored).
- **Turnovers** come from the ESPN team box scores. The raw play-by-play `turnover` flag also marks turnovers on downs and missed field goals.
- **Passers** come from `passer_resolved`, because `passer_player_name` is almost always empty.
- **Drive outcomes** come from the ESPN drives table.
- **Spread:** `tulane_spread` is from Tulane's point of view (negative means Tulane was favored).
- See [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md) for the grain, join keys, important columns, derived fields and quirks of every processed data file.

## Running the notebook

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter lab tulane_2026_football_eda.ipynb
# or re-execute from the command line:
jupyter nbconvert --to notebook --execute --inplace tulane_2026_football_eda.ipynb
```

The notebook locates the repository root relative to the working directory. Rebuild inputs are in ignored `raw/`; the notebook requires the schedule and betting parquet files to refit σ, and has no saved-calibration fallback.

## Rebuilding the data

The raw SportsDataverse downloads live in `raw/`, which is excluded from the repo because of its size (about 122 MB). To download them and rebuild every processed file:

```bash
python scripts/download.py
python scripts/build.py && python scripts/eda.py && python scripts/eda2.py && python scripts/eda3.py && python scripts/eda4.py
```

All game-derived tables and rankings filter completed games through Dec 24, 2026. Opponent-adjusted ratings are full-season values and can leak future information when used for earlier-game opponent context.

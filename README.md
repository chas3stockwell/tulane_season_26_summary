# Tulane Green Wave Football: 2026 Season Analysis

A data science look at Tulane's 2026 regular season. Tulane finished **6–6** (4–4 in the American Conference), yet ranked **110th of 138 FBS teams in net EPA per play**. The analysis covers the 12 regular-season games. The New Mexico Bowl vs. Wyoming (Thu Dec 24, 2026, 1:30 PM CT) is not included yet.

**Start here:** [`tulane_2026_football_eda.ipynb`](tulane_2026_football_eda.ipynb). It is already executed, so every table and chart shows up in GitHub's notebook viewer.

## What the notebook covers

| Section | Contents |
|---|---|
| 1. Overview & Data Setup | Data inventory, metric definitions, and known data quirks |
| 2. Season Trajectory | Game-by-game results, score margin vs. net EPA/play (r ≈ 0.90), one-score record, FBS efficiency map |
| 3. Angle 1: Expected Wins vs. Actual 6–6 | Expected wins from closing spreads, ESPN FPI, net EPA/play and Pythagorean points; Poisson-binomial tail probabilities; win-probability paths and high-leverage WPA; turnover variance |
| 4. Angle 2: Opponent-Adjusted QB Impact | Kadin Semonza vs. Trace Johnson: play-level EPA regressions and a success logit with opponent defense, down, distance, field position and play-type controls, game-clustered standard errors; whole-game permutation test; opponent-context check; efficiency vs. turnover tradeoff |
| 5. Angle 3: The Boom-or-Bust Offense | Yards/play vs. success rate, situational splits, pass/rush splits, drive outcomes from ESPN drives, and drive-level models linking early-down success, explosive plays and red-zone trips to points |
| 6. Angle 4: Defensive Failure Modes | Third-down conversions allowed by distance and play type (logit), explosive plays allowed by down and play type (logit), opponent red-zone volume, opponent-strength checks |
| 7. Roster Context & Next Modeling Steps | Talent composite, returning production, transfer portal balance, and ideas for follow-up models |
| 8. Critique Follow-ups | Team-offense/QB EPA reconciliation and shift-share; special teams, penalties and field position; player-box totals and roster match; QB/expected-wins sensitivity; drive-points prediction with game-grouped cross-validation |
| 9. Angle 5: Tulane vs. All of FBS | First-and-10 play-calling, offense by quarter, comeback wins, field goals, ranking robustness, and a bowl projection |

## Key findings

- **Every win was a comeback:** Tulane's win probability fell to 25% or lower in all six wins. It is the only one of 89 FBS teams with 6+ wins for which that is true.
- **First-and-10 runs:** −0.229 EPA/play, **135th of 138**, against +0.039 on first-and-10 passes. Tulane ran on 53% of first-and-10s.
- **Fourth-quarter offense:** 33rd in EPA/play, after ranking 106th, 100th and 85th in the first three quarters.
- **Record vs. efficiency:** 6–6, outscored 338–262, 5–7 against the spread, **5–1 in one-score games**, and 5 of 6 losses by 10+ points.
- **Expected wins:** about 5.2 from the closing spread, 6.0 from FPI, 4.8 from net EPA/play, and 4.2 from Pythagorean points. Six wins is above most of these but within normal variance (about a 40% chance of 6+ wins under the spread model).
- **QB change:** after adjustment, Trace Johnson was about **+0.23 EPA/play** better than Kadin Semonza (p ≈ 0.08), with a better success rate but more giveaways. With only 12 games the evidence is moderate: a whole-game permutation test gives p ≈ 0.04 for success rate and p ≈ 0.19 for EPA. The offense's overall EPA/play did not change, because runs by other players got worse.
- **Offense:** 48th in yards/play (6.04) but 126th in success rate (36.4%), 129th in early-down success, and 119th in red-zone EPA (−0.132, on only 75 plays). The bigger red-zone issue was volume: 30 trips vs. 55 for opponents, with similar scoring rates (80% vs. 78%). Whole-drive red-zone/explosive relationships are descriptive and post-treatment, not evidence that these events cause added points.
- **Defense:** 131st in third-down success allowed (48.1%) and 117th in explosive plays allowed (13.6%). 65% of the explosive plays allowed were runs. Opponents ran 165 red-zone plays against Tulane, compared with 75 for Tulane's offense.
- **Field goals:** 15 of 23 (116th), about 1.6 makes below expectation for the distances.
- **Ranking robustness:** the 110th-place net EPA ranking is 102nd after dropping every team's worst game and 101st without garbage time.
- **Bowl projection (made Dec 21):** a coin flip, with Tulane at about 49% vs. Wyoming. It ignores transfers, opt-outs and injuries.
- **Roster:** 76th in talent composite, 18% returning offensive production, and 20 transfers in vs. 26 out.
- **Follow-up robustness:** the EPA/play shift from Weeks 1–6 to Weeks 7–13 was −0.005 (within-category component −0.015, play-mix component +0.010). The adjusted Johnson coefficient was +0.229 EPA/play (+0.212 with recorded score/time controls), but only 1 of 12 games had QB-attributed plays from both starters; estimates remain observational.
- **Expected wins and drive prediction:** full-fit EPA expected wins were 4.81 vs 4.83 under leave-one-game-out predictions. A first-two-play drive model achieved 2.428 held-out MAE vs 2.620 for a starting-field-position-only baseline (277 drives, 12 held-out games); the point target is an ESPN-result proxy, not a causal model.
- **Player-box coverage:** 98.6% of Tulane player-season rows matched the roster by athlete ID; the leading player's share was 64.9% of passing attempts, 28.9% of rushing attempts, and 23.5% of receptions among threshold-eligible players.

## Data

All data comes from the public [SportsDataverse](https://github.com/orgs/sportsdataverse/repositories) release files (cfbfastR play-by-play and ESPN schedules, box scores, drives, betting lines and FPI). No API key is needed. The files were downloaded on Dec 21, 2026.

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

The notebook uses relative paths and reads the data files in this folder. It also works when launched from the parent folder or from a subfolder.
The checked-in notebook is cleanly re-executed from a fresh kernel with sequential execution counts and no error outputs. The repository does not include `raw/`; the notebook therefore preserves and uses its saved spread-calibration fallback (σ = 13.35 points).

## Rebuilding the data

The raw SportsDataverse downloads live in `raw/`, which is excluded from the repo because of its size (about 125 MB). To download them and rebuild every processed file:

```bash
python scripts/download.py
python scripts/build.py && python scripts/eda.py && python scripts/eda2.py && python scripts/eda3.py && python scripts/eda4.py
```

The release files are updated over time, so a rebuild after the bowl can change the numbers.

The notebook only needs `raw/` for one optional step: refitting the spread-to-win-probability scale on all 2026 games. Without `raw/`, it uses the saved calibration (σ = 13.35 points).

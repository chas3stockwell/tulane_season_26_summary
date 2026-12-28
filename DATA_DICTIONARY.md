# Data dictionary

This dictionary covers every processed data file in the repository root. Files originate in
public SportsDataverse/ESPN releases and were downloaded on December 28, 2026. Game-derived
outputs and FBS context are limited to completed games through December 24, 2026, inclusive.
`game_id`, `team_id`, and `athlete_id` are source identifiers; joins should not be inferred from display
names when an identifier is available. `raw/` downloads used to rebuild some derived files are
not checked in.

## Tulane season files

| File | Grain and key | Key columns and definitions |
|---|---|---|
| `tulane_2026_schedule_results.csv` | One row per Tulane game through Dec 24, including 12 regular-season games and the New Mexico Bowl; `game_id` | `week` and `season_type` retain ESPN values (bowl is season type 3, week 1); `game_label` labels the postseason game `Bowl`; `analysis_week` orders it after the regular season; `opponent` / `opponent_id`; `site`; scores, margin, result; closing Tulane-perspective `tulane_spread` (negative means favored); ATS fields and total points. Rows are ordered by date. |
| `tulane_2026_play_by_play.parquet` | One row per play/event in Tulane's 13 games; `game_id` + `game_row_number` (play order), with `id_play` as the source play identifier | `play_type`, `play_family`, `is_scrimmage`; `game_label` and `analysis_week` distinguish and order the Bowl; offense/defense teams; drive identifiers; down, distance, field position, yards; EPA/success/explosive; WP/WPA; resolved passer and rusher; turnover and penalty fields. Source-derived EPA/WP fields can be missing. |
| `tulane_2026_play_by_play.csv` | CSV export of the same play/event grain and fields as the Parquet play-by-play | Use the Parquet file for notebook analysis; CSV is retained as a portable flat-file copy. |
| `tulane_2026_scrimmage_plays.csv` | Scrimmage-only rows from the play-by-play; play identifier `id_play` | Same play-level definitions as above. Scrimmage means a rush or pass; sacks are included as passes. |
| `tulane_2026_drives.csv` | One row per ESPN drive/possession in a Tulane game; join with `game_id` + `drive_id` | Team, offense flag, ESPN result, starting field position/clock, plays, yards, score flag, week, game label, and opponent. `drive_id` is not a season-global key. |
| `tulane_2026_team_box.csv` | One row per team per game; `game_id` + `team_id` | Team totals including `firstDowns`, `thirdDownEff`, `fourthDownEff`, `totalYards`, `completionAttempts`, `rushingAttempts`, `totalPenaltiesYards`, `turnovers`, `fumblesLost`, and `interceptions`. |
| `tulane_2026_player_box.csv` | One row per athlete, game, and ESPN stat category; use `game_id` + `athlete_id` + `category` | Passing, rushing, receiving, defensive, kicking, punting, return, and fumble box-score columns. `completions/passingAttempts`, `fieldGoalsMade/fieldGoalAttempts`, and `extraPointsMade/extraPointAttempts` are combined made/attempt values and must be split before summing. `is_tulane`, `team`, `week`, and `opponent` identify team and game context. |
| `tulane_2026_roster.csv` | One row per rostered athlete; `athlete_id` | `position_abbreviation`, `experience_display_value` (class label), `experience_years`, and `team_id` support player/class joins. The player-box and roster ID populations do not fully match; report match rate and do not silently infer unmatched classes. |
| `tulane_2026_game_by_game_summary.csv` | One row per Tulane game; `game_id` | Schedule/result fields plus offense/defense scrimmage counts, EPA/play, success, passing/rushing EPA, turnovers, explosive rate, and net EPA. Efficiency fields derive from EPA-valid play-by-play scrimmage plays, not all game events. `off_turnovers` and `def_takeaways` are ESPN team box-score turnovers. |
| `tulane_2026_qb_splits.csv` | One row per quarterback for the season; `qb` | Derived totals/means for QB-attributed plays, EPA, success, dropbacks, rushes, sacks, turnovers, explosives, and yards/play. Passing plays are attributed via `passer_resolved`; a rush is attributed only when its named rusher is a recognized quarterback. `turnovers` counts interceptions and fumbles lost on those plays, not turnovers on downs. |
| `tulane_2026_situational_splits.csv` | One row per side and situation | `side`, `situation`, `plays`, `epa`, `sr`, `pass_rate`, `explosive`; `fbs_epa` and `fbs_sr` are FBS comparison baselines. Tulane values use its season play-by-play; FBS baselines are constructed from FBS-vs-FBS scrimmage plays. |
| `tulane_2026_games_adv_team_stats.csv` | ESPN advanced team-game rows for Tulane's 13 games, as provided by the source; `game_id` + `pos_team_id` | Advanced team-game penalty, special-teams and scrimmage fields. Missing values remain missing, not zero. |

## FBS context files

| File | Grain and key | Key columns and definitions |
|---|---|---|
| `fbs_2026_efficiency_ranks_fbs_vs_fbs.csv` | One row per FBS team; `team` | Derived scrimmage EPA, success, explosive, yards/play, turnover, passing/rushing, red-zone, early-down, third-down and sack metrics plus corresponding `_rank` columns. Built from FBS-offense vs FBS-defense scrimmage plays with nonmissing EPA; no garbage-time filter. Lower/better direction varies by metric and is reflected in the rank calculation. |
| `fbs_2026_ratings_adj_epa.csv` | One row per FBS team; `season` + `team_id` | Opponent-adjusted `adj_off_epa`, `adj_def_epa`, `adj_net`, FEI values, games and ranks. Ratings summarize the full 2026 season and therefore contain future information when used to model earlier plays. |
| `fbs_2026_espn_power_index_by_game.csv` | One row per team-game projection; `game_id` + `team_id` | `gameprojection` (percentage-point win projection in the notebook), `teampredptdiff`, `matchupquality`, and `teamadjgamescore`. The saved file has no snapshot/vintage timestamp. |
| `fbs_2026_team_talent.csv` | One row per team; `season` + `team_id` | `talent_composite`, `talent_rank`, `blue_chip_ratio`, and `n_recruits`. |
| `fbs_2026_returning_production.csv` | One row per team; `season` + `team_id` | `off_returning`, `def_returning`, `overall_returning`, player count, calculation basis, and `is_estimated`. |
| `fbs_2026_team_portal.csv` | One row per team; `season` + `team_id` | Roster count, transfers in/out, portal share, transfer talent in/out, and net transfer talent. |
| `fbs_2026_comeback_wins.csv` | One row per FBS team with a win through the Dec 24 cutoff; `team_id` | `wins`; `wins_from_25_or_lower` (wins in which win probability fell to 25% or lower); `highest_low_wp` (the least dramatic win: the highest of its per-win minimums). |
| `tulane_2026_fbs_context.csv` | One row per metric; `section` + `metric` | `tulane`, `fbs_median`, `rank` and `teams` for the notebook's Section 9. |
| `tulane_2026_bowl_projection.csv` | One row | Preserved pregame projected margin, margin SD and win probability vs. Wyoming, plus actual score/margin/result, Tulane spread and ATS result, and bowl offense/defense EPA per play. The pregame projection was Tulane −0.4 (SD 13.4, 49%); the actual result was Wyoming 34, Tulane 26; Tulane was +1.5 and did not cover. |
| `fbs_2026_team_summaries.parquet` | One ESPN team-season row per FBS team; `season` + `team_id` | `pos_team`, `division`, `conference`; offensive/defensive summary rates and counts including pass/rush rate, havoc, explosives, EPA/play, yards/play, success, red-zone and third-down success. Retained for context and not an input to the core play-level models. |

## Derived fields and analysis conventions

- **Scrimmage:** a rush or pass; sacks are passes. **Success** and base **EPA/WPA** are the source cfbfastR fields. **Explosive:** rushes of at least 10 yards or passes of at least 20 yards in the FBS efficiency build.
- **QB-attributed offense:** passing plays are assigned using `passer_resolved`; rushing plays are QB-attributed only when `rusher_player_name` matches the notebook's QB mapping. Unattributed rushes remain non-QB rushes. QB-attributed team contributions form mutually exclusive buckets in the follow-up.
- **Garbage time:** the notebook's QB sensitivity flag is exactly `wp_before < 0.05 or wp_before > 0.95` (strict inequalities, using the play-by-play field as stored). A missing `wp_before` is not flagged by this expression. Wider cutoffs shown in the sensitivity table are alternative definitions, not the primary definition.
- **Drive points in the follow-up:** ESPN drive `result` is proxied as 7 points for `TD`, 3 for `FG`, and 0 otherwise. This omits exact conversion/safety and return-score accounting; the model is a drive outcome proxy.
- **Field position:** play-by-play `yards_to_goal` is the offense's remaining yards to the opponent's goal line; smaller values are closer to scoring. Drive source categories in the follow-up are inferred from the preceding event and include an `Other / unknown` fallback.
- **EPA and WPA:** aggregates use available nonmissing values and show valid counts/coverage where relevant. Neither is converted directly into wins in the special-teams/penalty summaries.
- **Cutoff and calibration:** raw release files were downloaded Dec 28, 2026; games and FBS game-derived metrics are filtered to completed games through Dec 24, inclusive. Spread expected wins refit the normal spread scale on 943 completed games with lines through the cutoff (σ = 13.26); the notebook requires raw schedule and betting inputs and does not use a saved fallback.
- **Expected wins:** refreshed values are 5.60 (spread), 6.55 (ESPN FPI), 5.11 (net EPA) and 4.59 (Pythagorean points). Net-EPA expected wins use a season-fitted EPA-to-margin model and are in-sample unless explicitly labeled leave-one-game-out.
- **Known data variation:** the refreshed play-by-play FBS-vs-FBS calculation yields Tulane net EPA −0.089, rank 106/138; the published Medium refresh reports −0.091, rank 107/138. The ESPN FPI file has no snapshot/vintage timestamp; full-season opponent-adjusted ratings also leak future information when used as earlier-game opponent context.
- **One-score record:** selected by the realized final score margin, so comparisons restricted to one-score games condition on the outcome.
- **Player-box totals:** season totals sum the player/game/category records. Combined made/attempt columns are parsed before aggregation. Efficiency denominators use the corresponding parsed attempts, carries, or receptions. Roster class joins use `athlete_id`; unmatched IDs stay unmatched.

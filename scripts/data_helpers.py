from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
CUTOFF_DATE = pd.Timestamp("2026-12-24").date()


def completed_schedule():
    schedule = pd.read_parquet(RAW / "espn_cfb_schedules_cfb_schedule_2026.parquet")
    schedule["game_date_utc"] = pd.to_datetime(schedule.game_date, utc=True)
    local_dates = schedule.game_date_utc.dt.tz_convert("America/New_York").dt.date
    return schedule[
        schedule.home_score.notna()
        & schedule.away_score.notna()
        & (local_dates <= CUTOFF_DATE)
    ].copy()


def cutoff_game_ids():
    return set(completed_schedule().game_id)

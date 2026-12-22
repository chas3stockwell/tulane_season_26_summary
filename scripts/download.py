"""Download the raw 2026 SportsDataverse release files into raw/ (about 125 MB, no API key)."""
from pathlib import Path
from urllib.request import urlretrieve

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
BASE = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"

# (release tag, file name). Saved locally as "<tag>_<file name>".
FILES = [
    ("espn_cfb_schedules", "cfb_schedule_2026.parquet"),
    ("espn_cfb_betting", "betting_2026.parquet"),
    ("cfbfastR_cfb_pbp", "play_by_play_2026.parquet"),
    ("espn_cfb_rosters", "cfb_rosters_2026.parquet"),
    ("espn_cfb_drives", "drives_2026.parquet"),
    ("espn_cfb_team_box", "team_box_2026.parquet"),
    ("espn_cfb_player_box", "player_box_2026.parquet"),
    ("espn_cfb_adv_team", "adv_team_2026.parquet"),
    ("espn_cfb_power_index", "power_index_2026.parquet"),
    ("espn_cfb_team_summaries", "cfb_team_summaries_2026.parquet"),
    ("cfb_ratings", "cfb_ratings_2026.parquet"),
    ("cfb_team_talent", "cfb_team_talent_2026.parquet"),
    ("cfb_returning_production", "cfb_returning_production_2026.parquet"),
    ("cfb_team_portal", "cfb_team_portal_2026.parquet"),
]

if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    for tag, name in FILES:
        dest = RAW / f"{tag}_{name}"
        if dest.exists():
            print(f"have     {dest.name}")
            continue
        part = dest.with_suffix(".part")  # so an interrupted download is never mistaken for a finished one
        urlretrieve(f"{BASE}/{tag}/{name}", part)
        part.rename(dest)
        print(f"fetched  {dest.name}")

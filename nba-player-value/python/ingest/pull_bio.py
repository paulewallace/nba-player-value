"""Pull player bio / height context for one or more seasons → parquet."""

from __future__ import annotations

import argparse
import time

import pandas as pd
from nba_api.stats.endpoints import leaguedashplayerbiostats

from ingest.config import API_SLEEP_SECONDS, DEFAULT_SEASONS, RAW_DIR


def pull_bio_season(season: str) -> pd.DataFrame:
    time.sleep(API_SLEEP_SECONDS)
    bio = leaguedashplayerbiostats.LeagueDashPlayerBioStats(season=season)
    df = bio.get_data_frames()[0]
    df["SEASON"] = season
    return df


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--seasons",
        nargs="*",
        default=DEFAULT_SEASONS,
        help="NBA season strings, e.g. 2023-24",
    )
    args = parser.parse_args()

    frames = []
    for season in args.seasons:
        print(f"Pulling player bio: {season}")
        frames.append(pull_bio_season(season))

    df = pd.concat(frames, ignore_index=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out = RAW_DIR / "player_bio.parquet"
    df.to_parquet(out, index=False)
    print(f"Wrote {len(df):,} rows → {out}")


if __name__ == "__main__":
    main()

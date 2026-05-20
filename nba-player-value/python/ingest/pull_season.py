"""Pull LeagueDashPlayerStats (basic + advanced) per season → parquet."""

from __future__ import annotations

import argparse
import time

import pandas as pd
from nba_api.stats.endpoints import leaguedashplayerstats

from ingest.config import API_SLEEP_SECONDS, DEFAULT_SEASONS, RAW_DIR


def pull_player_season(season: str) -> pd.DataFrame:
    time.sleep(API_SLEEP_SECONDS)
    basic = leaguedashplayerstats.LeagueDashPlayerStats(
        season=season,
        per_mode_detailed="PerGame",
        measure_type_detailed_defense="Base",
    )
    time.sleep(API_SLEEP_SECONDS)
    advanced = leaguedashplayerstats.LeagueDashPlayerStats(
        season=season,
        per_mode_detailed="PerGame",
        measure_type_detailed_defense="Advanced",
    )
    df_basic = basic.get_data_frames()[0]
    df_adv = advanced.get_data_frames()[0]

    adv_cols = [
        c
        for c in df_adv.columns
        if c not in df_basic.columns or c in ("PLAYER_ID",)
    ]
    df = df_basic.merge(
        df_adv[adv_cols],
        on="PLAYER_ID",
        how="left",
        suffixes=("", "_adv"),
    )
    df["SEASON"] = season
    return df


def pull_all_seasons(seasons: list[str]) -> pd.DataFrame:
    frames = []
    for season in seasons:
        print(f"Pulling player season stats: {season}")
        frames.append(pull_player_season(season))
    return pd.concat(frames, ignore_index=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--seasons",
        nargs="*",
        default=DEFAULT_SEASONS,
        help="NBA season strings, e.g. 2023-24",
    )
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    df = pull_all_seasons(args.seasons)
    out = RAW_DIR / "player_season_stats.parquet"
    df.to_parquet(out, index=False)
    print(f"Wrote {len(df):,} rows → {out}")


if __name__ == "__main__":
    main()

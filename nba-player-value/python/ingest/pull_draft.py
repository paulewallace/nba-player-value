"""Pull draft history → parquet."""

from __future__ import annotations

import time

from nba_api.stats.endpoints import drafthistory

from ingest.config import API_SLEEP_SECONDS, RAW_DIR


def main() -> None:
    time.sleep(API_SLEEP_SECONDS)
    draft = drafthistory.DraftHistory()
    df = draft.get_data_frames()[0]

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out = RAW_DIR / "draft_history.parquet"
    df.to_parquet(out, index=False)
    print(f"Wrote {len(df):,} rows → {out}")


if __name__ == "__main__":
    main()

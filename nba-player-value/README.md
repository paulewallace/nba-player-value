# NBA Player Value

Portfolio case study: **which NBA players deliver the most production relative to draft capital?**

Built for a senior BI audience — modeled metrics, tested pipelines, and a clear business narrative — using only free tools and public data.

## Business question

You are the analytics advisor to a small-market team. Leadership needs to know:

- Who beats **replacement level** at their position?
- Which draft picks have **outperformed historical expectations**?
- Who looks like a **steal** vs **overpay** when cost is proxied by draft slot?

## Stack

| Layer | Tool |
|-------|------|
| Ingest | Python, [nba_api](https://github.com/swar/nba_api) |
| Storage | Parquet + DuckDB |
| Transform | dbt Core |
| Viz (planned) | Metabase or Streamlit |

## Quick start

```bash
cd nba-player-value
python3 -m venv .venv && source .venv/bin/activate
make setup
make ingest-quick    # ~2 min — one season
make transform
```

Query the mart:

```bash
duckdb data/nba.duckdb -c "SELECT player_name, season, value_above_replacement, contract_tier FROM mart_player_value ORDER BY value_above_replacement DESC LIMIT 15"
```

Full history:

```bash
make ingest          # 10 seasons — allow ~15 minutes
make transform
```

## Project layout

```text
nba-player-value/
├── python/ingest/       # API → parquet
├── dbt_nba/models/      # staging + marts
├── docs/                # metrics.md, architecture.md
├── data/raw/            # cached pulls (gitignored)
└── dashboards/          # screenshots + live links (week 4)
```

## Key outputs

- **`mart_player_value`** — production, replacement gap, draft surplus, contract tier
- **`mart_draft_surplus`** — draft-focused leaderboard
- **`docs/metrics.md`** — metric definitions for interviews

## Data sources

- [nba_api](https://github.com/swar/nba_api) — season stats, draft history, bios
- Optional later: salary CSV in `data/reference/`

## Disclaimer

Personal portfolio project. Not affiliated with the NBA or any team. Data via public endpoints; respect rate limits.

## Dashboard

```bash
make setup          # includes streamlit
make ingest-quick   # if data not loaded yet
make transform
make dashboard      # opens http://localhost:8501
```

Tabs: value vs draft pick scatter, steal/overpay leaderboards, draft surplus curve, player lookup.

## Roadmap

- [x] Week 1 — ingest + staging + core mart
- [x] Week 4 (partial) — Streamlit dashboard
- [ ] Week 2 — full 10-season ingest + salary merge
- [ ] Week 3 — draft expectation refinements (rookie years only)
- [ ] Week 4 — Loom walkthrough + sample GM memo

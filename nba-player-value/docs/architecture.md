# Architecture

```text
nba.com stats API (nba_api)
        │
        ▼
python/ingest/*.py  ──►  data/raw/*.parquet  (cached, gitignored)
        │
        ▼
dbt + DuckDB (read_parquet in staging views)
        │
        ├── staging: stg_player_season, stg_draft, stg_player_bio
        ├── intermediate: int_player_production
        └── marts: dim_player, mart_player_value, mart_draft_surplus
        │
        ▼
data/nba.duckdb  (materialized tables)
        │
        ▼
Streamlit dashboard (`dashboards/app.py` → `make dashboard`)
```

## Design choices

- **Parquet cache** avoids hitting NBA.com on every dbt run; CI can skip ingest and use release assets later.
- **DuckDB** gives warehouse-style SQL locally with zero cost.
- **dbt tests** enforce grain, not-null keys, and contract tier enums.
- **Draft pick as cost proxy** in v1 keeps the pipeline fully reproducible; add `data/reference/salaries.csv` in v2.

## Commands

```bash
make setup          # pip install
make ingest-quick   # one season smoke test
make ingest         # full 10-season pull (~15 min with rate limits)
make transform      # dbt run + test
```

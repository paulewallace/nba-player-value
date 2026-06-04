.PHONY: setup ingest ingest-quick transform export-mart test dashboard clean

PYTHON := PYTHONPATH=python python3
DBT_DIR := dbt_nba

setup:
	pip install -r requirements.txt

# Full pull: 10 seasons + draft + bio (respects API rate limits)
ingest:
	$(PYTHON) -m ingest.pull_season
	$(PYTHON) -m ingest.pull_draft
	$(PYTHON) -m ingest.pull_bio

# One season for smoke tests
ingest-quick:
	$(PYTHON) -m ingest.pull_season --seasons 2023-24
	$(PYTHON) -m ingest.pull_draft
	$(PYTHON) -m ingest.pull_bio --seasons 2023-24

transform:
	cd $(DBT_DIR) && dbt run && dbt test

export-mart:
	$(PYTHON) -c "import duckdb; con = duckdb.connect('data/nba.duckdb', read_only=True); con.sql(\"copy (select * from mart_player_value) to 'data/mart_player_value.parquet' (format parquet)\")"

test: transform

dashboard:
	streamlit run dashboards/app.py

clean:
	rm -rf $(DBT_DIR)/target $(DBT_DIR)/dbt_packages $(DBT_DIR)/logs
	rm -f data/nba.duckdb data/nba.duckdb.wal

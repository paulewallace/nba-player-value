"""NBA Player Value — portfolio dashboard."""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MART_PARQUET = PROJECT_ROOT / "data" / "mart_player_value.parquet"
DB_PATH = PROJECT_ROOT / "data" / "nba.duckdb"

st.set_page_config(
    page_title="NBA Player Value",
    page_icon="🏀",
    layout="wide",
)

@st.cache_data
def load_mart() -> pd.DataFrame:
    if MART_PARQUET.exists():
        return (
            pd.read_parquet(MART_PARQUET)
            .sort_values(["season", "player_name"])
            .reset_index(drop=True)
        )
    if DB_PATH.exists():
        import duckdb

        con = duckdb.connect(str(DB_PATH), read_only=True)
        df = con.sql("select * from mart_player_value order by season, player_name").df()
        con.close()
        return df
    st.error(
        "Data not found. Run `make ingest-quick && make transform && make export-mart`, "
        "or commit `data/mart_player_value.parquet` for deployment."
    )
    st.stop()


def filter_df(df: pd.DataFrame) -> pd.DataFrame:
    seasons = sorted(df["season"].dropna().unique(), reverse=True)
    season = st.sidebar.selectbox("Season", seasons)
    out = df[df["season"] == season].copy()

    teams = ["All"] + sorted(out["team_abbreviation"].dropna().unique().tolist())
    team = st.sidebar.selectbox("Team", teams)
    if team != "All":
        out = out[out["team_abbreviation"] == team]

    positions = ["All"] + sorted(out["position_group"].dropna().unique().tolist())
    pos = st.sidebar.selectbox("Position", positions)
    if pos != "All":
        out = out[out["position_group"] == pos]

    tiers = ["All", "steal", "anchor", "fair", "overpay"]
    tier = st.sidebar.selectbox("Contract tier", tiers)
    if tier != "All":
        out = out[out["contract_tier"] == tier]

    min_mpg = st.sidebar.slider("Min MPG", 0.0, 36.0, 15.0, 1.0)
    out = out[out["mpg"] >= min_mpg]
    return out


def kpi_row(df: pd.DataFrame) -> None:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Players", f"{len(df):,}")
    c2.metric("Avg VAR", f"{df['value_above_replacement'].mean():.0f}")
    c3.metric("Steals", int((df["contract_tier"] == "steal").sum()))
    c4.metric("Overpays", int((df["contract_tier"] == "overpay").sum()))


def value_vs_cost_chart(df: pd.DataFrame) -> None:
    st.subheader("Value vs draft cost")
    st.caption(
        "Higher VAR + later draft pick (top-right) = better surplus. "
        "Hover a point for player details."
    )
    chart_df = df.dropna(subset=["draft_pick", "value_above_replacement"]).copy()
    if chart_df.empty:
        st.info("No draft-pick data for this filter.")
        return

    chart = (
        alt.Chart(chart_df)
        .mark_circle(size=80, opacity=0.75)
        .encode(
            x=alt.X("draft_pick:Q", title="Draft pick"),
            y=alt.Y("value_above_replacement:Q", title="Value above replacement"),
            color=alt.Color("contract_tier:N", title="Contract tier"),
            tooltip=[
                alt.Tooltip("player_name:N", title="Player"),
                alt.Tooltip("team_abbreviation:N", title="Team"),
                alt.Tooltip("position_group:N", title="Position"),
                alt.Tooltip("draft_pick:Q", title="Draft pick"),
                alt.Tooltip("value_above_replacement:Q", title="VAR", format=".1f"),
                alt.Tooltip("draft_surplus:Q", title="Draft surplus", format=".1f"),
                alt.Tooltip("contract_tier:N", title="Tier"),
                alt.Tooltip("roster_role:N", title="Role"),
                alt.Tooltip("mpg:Q", title="MPG", format=".1f"),
            ],
        )
        .properties(height=450)
        .interactive()
    )
    st.altair_chart(chart, use_container_width=True)


def leaderboards(df: pd.DataFrame) -> None:
    st.subheader("Leaderboards")
    left, right = st.columns(2)
    cols = [
        "player_name",
        "team_abbreviation",
        "value_above_replacement",
        "draft_pick",
        "contract_tier",
        "roster_role",
    ]
    with left:
        st.markdown("**Top steals**")
        steals = df[df["contract_tier"] == "steal"].nlargest(15, "value_above_replacement")
        st.dataframe(steals[cols], hide_index=True, use_container_width=True)
    with right:
        st.markdown("**Top overpays**")
        over = df[df["contract_tier"] == "overpay"].nlargest(15, "value_above_replacement")
        st.dataframe(over[cols], hide_index=True, use_container_width=True)


def draft_chart(df: pd.DataFrame) -> None:
    st.subheader("Draft surplus by pick")
    draft = df.dropna(subset=["draft_pick", "draft_surplus"])
    if draft.empty:
        return
    agg = (
        draft.groupby("draft_pick", as_index=False)["draft_surplus"]
        .median()
        .sort_values("draft_pick")
    )
    st.line_chart(agg, x="draft_pick", y="draft_surplus")


def player_card(df: pd.DataFrame) -> None:
    st.subheader("Player lookup")
    names = df["player_name"].dropna().sort_values().tolist()
    if not names:
        return
    name = st.selectbox("Player", names)
    row = df[df["player_name"] == name].iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("VAR", f"{row['value_above_replacement']:.1f}")
    c2.metric("Contract tier", row["contract_tier"])
    c3.metric("Draft pick", int(row["draft_pick"]) if pd.notna(row["draft_pick"]) else "—")
    st.markdown(
        f"**{row['player_name']}** · {row['team_abbreviation']} · "
        f"{row['position_group']} · {row['roster_role']}  \n"
        f"MPG {row['mpg']:.1f} · TS% {row['ts_pct']:.1%} · "
        f"Net rating {row['net_rating']:.1f} · "
        f"Draft surplus {row['draft_surplus']:.1f}"
    )


def main() -> None:
    st.title("NBA Player Value")
    st.markdown(
        "Production vs replacement and draft-capital efficiency — "
        "[metrics docs](../docs/metrics.md)"
    )

    df = load_mart()
    filtered = filter_df(df)
    kpi_row(filtered)

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Value vs cost", "Leaderboards", "Draft picks", "Player lookup"]
    )
    with tab1:
        value_vs_cost_chart(filtered)
    with tab2:
        leaderboards(filtered)
    with tab3:
        draft_chart(filtered)
    with tab4:
        player_card(filtered)


if __name__ == "__main__":
    main()

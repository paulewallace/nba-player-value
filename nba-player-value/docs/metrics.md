# Metrics dictionary

## Grain

One row per **player_id + season** in `mart_player_value`.

## Production score

Composite z-score within season (not WAR):

```
production_score = z(pts_per36) + z(ast_per36) + z(reb_per36) + z(net_rating)
```

Per-36 rates use `stat_per_game * 36 / mpg`.

## Replacement baseline

- Pool: players with **8–20 MPG** in that season
- Group: `position_group` (G / F / C derived from height in v1: &lt;6'4&quot; G, ≥6'10&quot; C, else F)
- Baseline: **25th percentile** of `production_score` in the pool

## Value above replacement (VAR)

```
production_above_replacement = production_score - replacement_baseline
value_above_replacement = production_above_replacement * (total_minutes / 48)
```

Minutes-weighted so high-minute contributors rank appropriately.

## Draft surplus

- `expected_value_by_pick`: median VAR for all players drafted at pick *N* (drafts 2000–2020)
- `draft_surplus = value_above_replacement - expected_value_by_pick`

Lower draft pick number = higher cost proxy in v1 (no salary file required).

## Contract tier (v1 uses draft pick as cost proxy)

| Tier | Rule |
|------|------|
| steal | Top value quartile, bottom cost quartile (high pick number) |
| anchor | Top value quartile, top cost quartile (lottery pick) |
| overpay | Bottom half value, top cost quartile |
| fair | Everything else |

## Roster role

| Role | Rule |
|------|------|
| star | MPG ≥ 28 and top value quartile |
| starter | MPG ≥ 24 |
| rotation | MPG ≥ 8 |
| depth | Below rotation threshold |

## Filters

Leaderboard mart rows require **≥ 500 total minutes** in the season.

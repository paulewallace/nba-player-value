with production as (
    select * from {{ ref('int_player_production') }}
),

draft_expectation as (
    select
        d.draft_pick,
        median(p.value_above_replacement) as expected_value_by_pick
    from {{ ref('stg_draft') }} d
    inner join production p on d.player_id = p.player_id
    where try_cast(left(d.draft_season, 4) as integer) between 2000 and 2020
    group by 1
),

enriched as (
    select
        p.player_id,
        p.player_name,
        p.team_abbreviation,
        p.season,
        p.age,
        p.position_group,
        p.games_played,
        p.total_minutes,
        p.mpg,
        p.pts_per_game,
        p.ts_pct,
        p.usg_pct,
        p.net_rating,
        p.production_score,
        p.replacement_baseline,
        p.production_above_replacement,
        p.value_above_replacement,
        dp.draft_pick,
        dp.draft_round,
        dp.draft_season,
        de.expected_value_by_pick,
        p.value_above_replacement - de.expected_value_by_pick as draft_surplus,
        ntile(4) over (
            partition by p.season
            order by p.value_above_replacement desc nulls last
        ) as value_quartile,
        ntile(4) over (
            partition by p.season
            order by coalesce(dp.draft_pick, 60) asc nulls last
        ) as cost_quartile
    from production p
    left join {{ ref('dim_player') }} dp on p.player_id = dp.player_id
    left join draft_expectation de on dp.draft_pick = de.draft_pick
),

with_role as (
    select
        *,
        case
            when mpg >= 28 and value_quartile = 1 then 'star'
            when mpg >= 24 then 'starter'
            when mpg >= {{ var('min_mpg_replacement_pool') }} then 'rotation'
            else 'depth'
        end as roster_role
    from enriched
),

tiers as (
    select
        *,
        case
            when value_quartile = 1 and cost_quartile >= 3 then 'steal'
            when value_quartile = 1 and cost_quartile = 1 then 'anchor'
            when value_quartile >= 3 and cost_quartile = 1 then 'overpay'
            else 'fair'
        end as contract_tier
    from with_role
)

select * from tiers
where total_minutes >= {{ var('min_minutes_leaderboard') }}

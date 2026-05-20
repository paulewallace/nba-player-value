with season_stats as (
    select
        s.*,
        coalesce(b.position_group, 'U') as position_group
    from {{ ref('stg_player_season') }} s
    left join {{ ref('stg_player_bio') }} b
        on s.player_id = b.player_id
        and s.season = b.bio_season
),

z_scores as (
    select
        *,
        (pts_per36 - avg(pts_per36) over (partition by season))
            / nullif(stddev_pop(pts_per36) over (partition by season), 0) as z_pts_per36,
        (ast_per36 - avg(ast_per36) over (partition by season))
            / nullif(stddev_pop(ast_per36) over (partition by season), 0) as z_ast_per36,
        (reb_per36 - avg(reb_per36) over (partition by season))
            / nullif(stddev_pop(reb_per36) over (partition by season), 0) as z_reb_per36,
        (net_rating - avg(net_rating) over (partition by season))
            / nullif(stddev_pop(net_rating) over (partition by season), 0) as z_net_rating
    from season_stats
    where total_minutes >= 100
),

scored as (
    select
        *,
        coalesce(z_pts_per36, 0)
            + coalesce(z_ast_per36, 0)
            + coalesce(z_reb_per36, 0)
            + coalesce(z_net_rating, 0) as production_score
    from z_scores
),

replacement_pool as (
    select
        season,
        position_group,
        percentile_cont(0.25) within group (order by production_score) as replacement_baseline
    from scored
    where mpg between {{ var('min_mpg_replacement_pool') }} and {{ var('max_mpg_replacement_pool') }}
    group by 1, 2
)

select
    s.*,
    r.replacement_baseline,
    s.production_score - r.replacement_baseline as production_above_replacement,
    (s.production_score - r.replacement_baseline) * (s.total_minutes / 48.0) as value_above_replacement
from scored s
left join replacement_pool r
    on s.season = r.season
    and s.position_group = r.position_group

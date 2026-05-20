with bio_ranked as (
    select
        *,
        row_number() over (partition by player_id order by bio_season desc) as rn
    from {{ ref('stg_player_bio') }}
),

bio as (
    select * from bio_ranked where rn = 1
),

draft as (
    select
        player_id,
        min(draft_pick) as draft_pick,
        min(draft_round) as draft_round,
        min(draft_season) as draft_season
    from {{ ref('stg_draft') }}
    group by 1
)

select
    coalesce(b.player_id, d.player_id) as player_id,
    coalesce(b.player_name, 'Unknown') as player_name,
    b.position_group,
    b.position,
    d.draft_pick,
    d.draft_round,
    d.draft_season
from bio b
full outer join draft d on b.player_id = d.player_id

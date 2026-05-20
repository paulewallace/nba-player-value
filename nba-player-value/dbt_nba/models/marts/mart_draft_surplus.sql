select
    player_id,
    player_name,
    draft_season,
    draft_pick,
    draft_round,
    season,
    value_above_replacement,
    draft_surplus,
    contract_tier,
    roster_role
from {{ ref('mart_player_value') }}
where draft_pick is not null
order by season desc, draft_surplus desc nulls last

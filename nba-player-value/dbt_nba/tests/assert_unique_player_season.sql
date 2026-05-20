select
    player_id,
    season,
    count(*) as row_count
from {{ ref('mart_player_value') }}
group by 1, 2
having count(*) > 1

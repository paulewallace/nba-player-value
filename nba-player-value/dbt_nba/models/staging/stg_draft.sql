with source as (
    select * from read_parquet('{{ var("project_root", "../") }}data/raw/draft_history.parquet')
)

select
    cast(PERSON_ID as integer) as player_id,
    PLAYER_NAME as player_name,
    SEASON as draft_season,
    ROUND_NUMBER as draft_round,
    OVERALL_PICK as draft_pick,
    TEAM_CITY || ' ' || TEAM_NAME as draft_team
from source

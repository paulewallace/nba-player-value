with source as (
    select * from read_parquet('{{ var("project_root", "../") }}data/raw/player_bio.parquet')
),

with_position as (
    select
        *,
        case
            when PLAYER_HEIGHT_INCHES < 76 then 'G'
            when PLAYER_HEIGHT_INCHES >= 82 then 'C'
            else 'F'
        end as position_group_derived
    from source
)

select
    cast(PLAYER_ID as integer) as player_id,
    PLAYER_NAME as player_name,
    position_group_derived as position_group,
    PLAYER_HEIGHT as position,
    cast(AGE as double) as age,
    cast(PLAYER_HEIGHT_INCHES as double) as height_inches,
    cast(PLAYER_WEIGHT as double) as weight_lbs,
    SEASON as bio_season
from with_position

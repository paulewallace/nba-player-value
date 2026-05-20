with source as (
    select * from read_parquet('{{ var("project_root", "../") }}data/raw/player_season_stats.parquet')
),

renamed as (
    select
        cast(PLAYER_ID as integer) as player_id,
        PLAYER_NAME as player_name,
        TEAM_ID as team_id,
        TEAM_ABBREVIATION as team_abbreviation,
        cast(AGE as double) as age,
        cast(GP as integer) as games_played,
        cast(MIN as double) as mpg,
        cast(MIN as double) * cast(GP as double) as total_minutes,
        cast(PTS as double) as pts_per_game,
        cast(REB as double) as reb_per_game,
        cast(AST as double) as ast_per_game,
        cast(TS_PCT as double) as ts_pct,
        cast(USG_PCT as double) as usg_pct,
        cast(NET_RATING as double) as net_rating,
        cast(OFF_RATING as double) as off_rating,
        cast(DEF_RATING as double) as def_rating,
        cast(PIE as double) as pie,
        SEASON as season,
    from source
),

per36 as (
    select
        *,
        case when mpg > 0 then pts_per_game * 36 / mpg else null end as pts_per36,
        case when mpg > 0 then reb_per_game * 36 / mpg else null end as reb_per36,
        case when mpg > 0 then ast_per_game * 36 / mpg else null end as ast_per36
    from renamed
    where mpg > 0 and games_played > 0
)

select * from per36

CREATE TABLE IF NOT EXISTS matches (
    season    TEXT,
    match_date TEXT,     -- TODO: перевести в YYYY-MM-DD
    home_team TEXT,
    away_team TEXT,
    fthg      INTEGER,   -- голы хозяев за матч
    ftag      INTEGER,   -- голы гостей за матч
    ftr       TEXT,      -- H / D / A
    hthg      INTEGER,   -- голы хозяев за 1-й тайм
    htag      INTEGER,
    htr       TEXT,
    referee   TEXT,
    hs        INTEGER,   -- удары хозяев
    as_       INTEGER,   -- удары гостей (AS занято в SQL)
    hst       INTEGER,   -- удары в створ
    ast       INTEGER,
    hf        INTEGER,   -- фолы
    af        INTEGER,
    hc        INTEGER,   -- угловые
    ac        INTEGER,
    hy        INTEGER,   -- жёлтые
    ay        INTEGER,
    hr        INTEGER,   -- красные
    ar        INTEGER
)

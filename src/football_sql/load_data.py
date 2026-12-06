import csv
import sqlite3
from datetime import datetime

COLUMNS = {
    "Date": "match_date", "HomeTeam": "home_team", "AwayTeam": "away_team",
    "FTHG": "fthg", "FTAG": "ftag", "FTR": "ftr",
    "HTHG": "hthg", "HTAG": "htag", "HTR": "htr",
    "Referee": "referee",
    "HS": "hs", "AS": "as_", "HST": "hst", "AST": "ast",
    "HF": "hf", "AF": "af", "HC": "hc", "AC": "ac",
    "HY": "hy", "AY": "ay", "HR": "hr", "AR": "ar",
}


def load_data_to_db(file_path:str, season:str):
    with open(file_path, encoding="utf8") as csvfile:
        reader = csv.DictReader(csvfile)

        with sqlite3.connect("football.db") as conn:
            conn.executescript(open("schema.sql").read())
            conn.execute("DELETE FROM matches where season = ?", (season,))

            db_cols = ["season"] + list(COLUMNS.values())
            placeholders = ", ".join("?" for _ in db_cols)
            sql = f"INSERT INTO matches ({', '.join(db_cols)}) VALUES ({placeholders})"

            for row in reader:
                row["Date"] = datetime.strptime(row["Date"], "%d/%m/%Y").date().isoformat()
                values = [season] + [row[csv_col] for csv_col in COLUMNS]
                conn.execute(sql, values)


        conn.close()

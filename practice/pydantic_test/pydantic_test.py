from datetime import date
from pydantic import BaseModel

class Match(BaseModel):
    match_date: date
    home: str
    away: str
    home_goals:int
    away_goals: int

if __name__ == '__main__':
    with open("test.json", encoding="utf-8") as f:
        data = f.read()

    json_data = Match.model_validate_json(data)

    print(json_data)
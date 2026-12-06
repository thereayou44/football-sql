from football_sql.model import ask
from football_sql.sql_gen import question_to_sql
from load_data import load_data_to_db

load_data_to_db("../../data/24_25.csv", "2425")
load_data_to_db("../../data/26_27.csv", "2627")

print(ask("Погода в Бресте?"))
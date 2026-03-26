import pandas as pd

DATA_PATH = "Dataset/PSL Complete Dataset (2016-2025).csv"

df = pd.read_csv(DATA_PATH)

df["player_dismissed_status"] = df["player_dismissed"].fillna("not out")

matches = df.groupby("match_id").agg({
    'date':'first',
    'season':'first',
    'venue':'first',
    'winner':'first',
    'win_by':'first',
    'match_type':'first',
    'player_of_match':'first',
    'umpire_1':'first',
    'umpire_2':'first'
}).reset_index()

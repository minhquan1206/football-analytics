from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data_clean"

FILES = [
    "appearances.csv", "games.csv", "leagues.csv",
    "players.csv", "shots.csv", "teams.csv", "teamstats.csv",
]

for name in FILES:
    path = DATA_DIR / name
    if not path.exists():
        print(f"MISSING: {name}")
        continue
    df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    na_top = df.isna().mean().sort_values(ascending=False).head(3).round(3).to_dict()
    print(f"\n=== {name} | shape={df.shape} | top_na={na_top} ===")
    print(df.head(2))

app = pd.read_csv(DATA_DIR / "appearances.csv", encoding="utf-8-sig", low_memory=False)
print("\n[CHECK xGoals max/min]:", app[["xGoals", "xGoalsChain", "xGoalsBuildup"]].agg(["min", "max"]))
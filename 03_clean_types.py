from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data_clean"
EXPORT_DIR = BASE_DIR / "exports"
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

games = pd.read_csv(DATA_DIR / "games.csv", encoding="utf-8-sig", low_memory=False)
teamstats = pd.read_csv(DATA_DIR / "teamstats.csv", encoding="utf-8-sig", low_memory=False)
shots = pd.read_csv(DATA_DIR / "shots.csv", encoding="utf-8-sig", low_memory=False)

# 1. Ép kiểu ngày & đếm NaT
for name, df in [("games", games), ("teamstats", teamstats)]:
    if "date" in df.columns:
        parsed = pd.to_datetime(df["date"], errors="coerce")
        print(f"{name}.date NaT count:", int(parsed.isna().sum()))

# 2. Kiểm tra biên độ xGoal & thời gian ở shots
xg_col = "xGoal" if "xGoal" in shots.columns else "xGoals"
if xg_col in shots.columns:
    out_of_range = ((shots[xg_col] < 0) | (shots[xg_col] > 1)).sum()
    print(f"shots.{xg_col} ngoài [0, 1]: {int(out_of_range)}")

for col in ("minute", "time"):
    if col in shots.columns:
        neg = (shots[col] < 0).sum()
        print(f"shots.{col} < 0: {int(neg)}")

# 3. Tóm tắt cột thiếu dữ liệu ở games
na_games = (
    games.isna()
    .mean()
    .loc[lambda s: s > 0]
    .sort_values(ascending=False)
    .round(4)
    .reset_index()
)
na_games.columns = ["column", "na_ratio"]
na_games.to_csv(EXPORT_DIR / "qa_games_na.csv", index=False, encoding="utf-8-sig")
print("Đã lưu exports/qa_games_na.csv")
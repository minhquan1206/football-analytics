from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data_clean"
OUT_DIR = BASE_DIR / "data_agg"
OUT_DIR.mkdir(parents=True, exist_ok=True)

appearances = pd.read_csv(DATA_DIR / "appearances.csv", encoding="utf-8-sig", low_memory=False)
shots = pd.read_csv(DATA_DIR / "shots.csv", encoding="utf-8-sig", low_memory=False)

# 1. Gom appearances theo (gameID, playerID)
app_cols = [c for c in ["goals", "ownGoals", "shots", "xGoals", "xGoalsChain", "xGoalsBuildup", "assists", "keyPasses", "xAssists", "time"] if c in appearances.columns]
app_agg = (
    appearances
    .groupby(["gameID", "playerID"], as_index=False)[app_cols]
    .sum()
)

# Kiểm tra đối chiếu tổng trước / sau groupby
for col in ["xGoals", "time"]:
    if col in appearances.columns:
        diff = abs(appearances[col].sum() - app_agg[col].sum())
        print(f"appearances.{col} diff before/after agg: {diff:.6f}")

# 2. Gom shots theo (gameID, shooterID)
shooter_col = "shooterID" if "shooterID" in shots.columns else "playerID"
xg_col = "xGoal" if "xGoal" in shots.columns else "xGoals"

shots_agg = (
    shots
    .groupby(["gameID", shooter_col], as_index=False)
    .agg(
        shots_cnt=("gameID", "size"),
        sum_xGoal=(xg_col, "sum"),
    )
    .rename(columns={shooter_col: "playerID"})
)

print(f"shots.{xg_col} diff before/after agg: {abs(shots[xg_col].sum() - shots_agg['sum_xGoal'].sum()):.6f}")

app_agg.to_csv(OUT_DIR / "appearances_game_player.csv", index=False, encoding="utf-8-sig")
shots_agg.to_csv(OUT_DIR / "shots_game_player.csv", index=False, encoding="utf-8-sig")
print("Đã lưu data_agg/appearances_game_player.csv và shots_game_player.csv")
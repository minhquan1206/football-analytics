from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data_clean"

games = pd.read_csv(DATA_DIR / "games.csv", encoding="utf-8-sig", low_memory=False)
teamstats = pd.read_csv(DATA_DIR / "teamstats.csv", encoding="utf-8-sig", low_memory=False)
appearances = pd.read_csv(DATA_DIR / "appearances.csv", encoding="utf-8-sig", low_memory=False)
shots = pd.read_csv(DATA_DIR / "shots.csv", encoding="utf-8-sig", low_memory=False)

print("games.gameID unique:", games["gameID"].is_unique)
print("teamstats dup (gameID, teamID):", teamstats.duplicated(["gameID", "teamID"]).sum())
print("appearances dup (gameID, playerID):", appearances.duplicated(["gameID", "playerID"]).sum())

orphan_teamstats = (~teamstats["gameID"].isin(games["gameID"])).sum()
orphan_appearances = (~appearances["gameID"].isin(games["gameID"])).sum()
orphan_shots = (~shots["gameID"].isin(games["gameID"])).sum()
print(f"orphan gameID -> teamstats={orphan_teamstats}, appearances={orphan_appearances}, shots={orphan_shots}")

print("\nSeasons in games:")
print(games["season"].value_counts().sort_index())
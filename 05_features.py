from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data_clean"
AGG_DIR = BASE_DIR / "data_agg"
OUT_DIR = BASE_DIR / "exports"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def pick_col(df: pd.DataFrame, candidates: list[str], fallback_idx: int | None = None) -> str | None:
    for col in candidates:
        if col in df.columns:
            return col
    if fallback_idx is not None and fallback_idx < len(df.columns):
        return df.columns[fallback_idx]
    return None


def safe_merge_meta(df: pd.DataFrame, meta: pd.DataFrame) -> pd.DataFrame:
    drop_cols = [c for c in ["season", "leagueID"] if c in df.columns and c != "gameID"]
    if drop_cols:
        df = df.drop(columns=drop_cols)
    return df.merge(meta, on="gameID", how="left", validate="many_to_one")


games = pd.read_csv(DATA_DIR / "games.csv", encoding="utf-8-sig", low_memory=False)
teamstats = pd.read_csv(DATA_DIR / "teamstats.csv", encoding="utf-8-sig", low_memory=False)
teams = pd.read_csv(DATA_DIR / "teams.csv", encoding="utf-8-sig", low_memory=False)
leagues = pd.read_csv(DATA_DIR / "leagues.csv", encoding="utf-8-sig", low_memory=False)
players = pd.read_csv(DATA_DIR / "players.csv", encoding="utf-8-sig", low_memory=False)

app_gp = pd.read_csv(AGG_DIR / "appearances_game_player.csv", encoding="utf-8-sig", low_memory=False)
shots_gp = pd.read_csv(AGG_DIR / "shots_game_player.csv", encoding="utf-8-sig", low_memory=False)

season_col = pick_col(games, ["season", "Season", "year", "Year"])
if season_col is None:
    raise KeyError(f"Không tìm thấy cột mùa giải trong games.csv: {list(games.columns)}")

meta_cols = [c for c in ["gameID", season_col, "leagueID"] if c in games.columns]
game_meta = games[meta_cols].drop_duplicates("gameID").rename(columns={season_col: "season"})

# 1. Bảng hiệu suất đội bóng theo mùa
ts = safe_merge_meta(teamstats, game_meta)

team_col = pick_col(teams, ["name", "team_name", "title"], fallback_idx=1)
league_col = pick_col(leagues, ["name", "league_name", "title"], fallback_idx=1)

if team_col:
    ts = ts.merge(
        teams[["teamID", team_col]].drop_duplicates("teamID").rename(columns={team_col: "team_name"}),
        on="teamID", how="left", validate="many_to_one",
    )
else:
    ts["team_name"] = ts["teamID"].astype(str)

if "leagueID" in ts.columns and league_col:
    ts = ts.merge(
        leagues[["leagueID", league_col]].drop_duplicates("leagueID").rename(columns={league_col: "league_name"}),
        on="leagueID", how="left", validate="many_to_one",
    )
else:
    ts["league_name"] = "unknown"

goal_col = pick_col(ts, ["goals", "Goals"])
xg_col = pick_col(ts, ["xGoals", "xGoal"])
if goal_col and xg_col:
    ts["goals_minus_xg"] = ts[goal_col] - ts[xg_col]

team_season = (
    ts.groupby(["season", "league_name", "teamID", "team_name"], as_index=False, dropna=False)
    .agg(
        matches=("gameID", "nunique"),
        goals=(goal_col, "sum") if goal_col else ("gameID", "size"),
        xGoals=(xg_col, "sum") if xg_col else ("gameID", "size"),
        goals_minus_xg=("goals_minus_xg", "sum") if "goals_minus_xg" in ts.columns else ("gameID", "size"),
    )
)
team_season.to_csv(OUT_DIR / "team_season_summary.csv", index=False, encoding="utf-8-sig")
print("team_season_summary shape:", team_season.shape)

# 2. Bảng cầu thủ theo mùa (lọc tối thiểu 450 phút)
player_gp = app_gp.merge(
    shots_gp[["gameID", "playerID", "shots_cnt", "sum_xGoal"]],
    on=["gameID", "playerID"], how="left", validate="one_to_one",
)
player_gp["shots_cnt"] = player_gp["shots_cnt"].fillna(0)
player_gp["sum_xGoal"] = player_gp["sum_xGoal"].fillna(0)
player_gp = safe_merge_meta(player_gp, game_meta)

min_col = pick_col(player_gp, ["time", "minutes"])
xg_p_col = pick_col(player_gp, ["xGoals", "xGoal"])
xa_p_col = pick_col(player_gp, ["xAssists", "xAssist"])

player_season = (
    player_gp.groupby(["season", "playerID"], as_index=False, dropna=False)
    .agg(
        matches=("gameID", "nunique"),
        minutes=(min_col, "sum") if min_col else ("gameID", "size"),
        goals=("goals", "sum") if "goals" in player_gp.columns else ("gameID", "size"),
        assists=("assists", "sum") if "assists" in player_gp.columns else ("gameID", "size"),
        xGoals=(xg_p_col, "sum") if xg_p_col else ("gameID", "size"),
        xAssists=(xa_p_col, "sum") if xa_p_col else ("gameID", "size"),
        shots_cnt=("shots_cnt", "sum"),
    )
)

player_name_col = pick_col(players, ["name", "player_name"], fallback_idx=1)
if player_name_col:
    player_season = player_season.merge(
        players[["playerID", player_name_col]].drop_duplicates("playerID").rename(columns={player_name_col: "player_name"}),
        on="playerID", how="left", validate="many_to_one",
    )
else:
    player_season["player_name"] = player_season["playerID"].astype(str)

player_season_450 = player_season[player_season["minutes"] >= 450].copy()
minutes_safe = player_season_450["minutes"].replace(0, pd.NA)
player_season_450["xg_per_90"] = (player_season_450["xGoals"] / minutes_safe) * 90
player_season_450["xa_per_90"] = (player_season_450["xAssists"] / minutes_safe) * 90
player_season_450["xg_xa_per_90"] = player_season_450["xg_per_90"].fillna(0) + player_season_450["xa_per_90"].fillna(0)

player_season_450.to_csv(OUT_DIR / "player_season_450.csv", index=False, encoding="utf-8-sig")
print("player_season_450 shape:", player_season_450.shape)
print(
    player_season_450.sort_values("xg_xa_per_90", ascending=False)[
        ["season", "player_name", "minutes", "xg_xa_per_90"]
    ].head(5)
)
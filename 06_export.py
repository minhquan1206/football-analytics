from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
EXPORT_DIR = BASE_DIR / "exports"
DB_PATH = BASE_DIR / "football.db"

tables = {
    "team_season_summary": EXPORT_DIR / "team_season_summary.csv",
    "player_season_450": EXPORT_DIR / "player_season_450.csv",
    "qa_games_na": EXPORT_DIR / "qa_games_na.csv",
}

with sqlite3.connect(DB_PATH) as conn:
    for table_name, csv_path in tables.items():
        if not csv_path.exists():
            print(f"SKIP (missing): {csv_path.name}")
            continue
        df = pd.read_csv(csv_path, encoding="utf-8-sig", low_memory=False)
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        print(f"Loaded {table_name}: {df.shape}")

    conn.execute("DROP VIEW IF EXISTS v_top_players_xg_xa")
    conn.execute("""
        CREATE VIEW v_top_players_xg_xa AS
        SELECT season, player_name, minutes, ROUND(xg_xa_per_90, 3) AS xg_xa_per_90
        FROM player_season_450
        ORDER BY xg_xa_per_90 DESC
    """)

    conn.execute("DROP VIEW IF EXISTS v_team_overperform_xg")
    conn.execute("""
        CREATE VIEW v_team_overperform_xg AS
        SELECT season, league_name, team_name, matches, ROUND(goals_minus_xg, 2) AS goals_minus_xg
        FROM team_season_summary
        ORDER BY goals_minus_xg DESC
    """)

    top_players = pd.read_sql("SELECT * FROM v_top_players_xg_xa LIMIT 5", conn)
    print("\n[SQL VIEW] v_top_players_xg_xa:")
    print(top_players.to_string(index=False))
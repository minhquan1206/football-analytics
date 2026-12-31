from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "data_raw" if (BASE_DIR / "data_raw").exists() else BASE_DIR
OUT_DIR = BASE_DIR / "data_clean"
OUT_DIR.mkdir(parents=True, exist_ok=True)

CSV_FILES = [
    "appearances.csv",
    "games.csv",
    "leagues.csv",
    "players.csv",
    "shots.csv",
    "teams.csv",
    "teamstats.csv",
]

for name in CSV_FILES:
    src = SRC_DIR / name
    if not src.exists():
        print(f"SKIP {name}: not found in {SRC_DIR}")
        continue

    df = None
    used_enc = None
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin1"):
        try:
            df = pd.read_csv(src, encoding=enc, low_memory=False)
            used_enc = enc
            break
        except UnicodeDecodeError:
            df = None

    if df is None:
        raise RuntimeError(f"Không đọc được {name}")

    df.columns = [c.strip() for c in df.columns]
    dst = OUT_DIR / name
    df.to_csv(dst, index=False, encoding="utf-8-sig")
    print(f"OK {name}: {len(df)} rows | read={used_enc} -> saved=utf-8-sig")
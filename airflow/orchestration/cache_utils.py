from pathlib import Path
import pandas as pd

def cache_dfs_as_csv(dfs: dict, cache_dir: Path):
    cache_dir.mkdir(parents=True, exist_ok=True)
    for name, df in dfs.items():
        safe = str(name).replace(".csv", "").replace(" ", "_")
        pd.DataFrame(df).to_csv(cache_dir / f"{safe}.csv", index=False)

def read_cached_csvs(cache_dir: Path) -> dict:
    cache_dir.mkdir(parents=True, exist_ok=True)
    out = {}
    for csv in sorted(cache_dir.glob("*.csv")):
        out[csv.stem] = pd.read_csv(csv)
    return out

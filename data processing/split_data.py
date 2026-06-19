import polars as pl
from pathlib import Path

SRC_DIR = Path("D:/nir/final_features")
TRAIN_DIR = Path("D:/nir/train")
TEST_DIR = Path("D:/nir/test")

TRAIN_DIR.mkdir(exist_ok=True)
TEST_DIR.mkdir(exist_ok=True)

for f in sorted(SRC_DIR.glob("final_*_split.parquet")):
    year = f.stem.replace("final_", "").replace("_split", "")
    out_train = TRAIN_DIR / f"train_{year}.parquet"
    out_test = TEST_DIR / f"test_{year}.parquet"

    if out_train.exists() and out_test.exists():
        print(f"{year}: уже разделён, пропускаю")
        continue

    lf = pl.scan_parquet(f)
    lf.filter(pl.col("split") == "train").sink_parquet(out_train, compression="zstd")
    lf.filter(pl.col("split") == "test").sink_parquet(out_test, compression="zstd")
    print(f"{year}: разделён")
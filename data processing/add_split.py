import polars as pl
from pathlib import Path

FINAL_DIR = Path("D:/nir/final_features")

for f in sorted(FINAL_DIR.glob("final_*.parquet")):
    out = f.parent / f"{f.stem}_split.parquet"
    if out.exists():
        print(f"{f.name}: уже со split, пропускаю")
        continue

    print(f"Добавляю split в {f.name}")
    lf = pl.scan_parquet(f)
    # 80% train, 20% test на основе хеша IDTRANCHE
    lf = lf.with_columns(
        pl.when(pl.col("IDTRANCHE").hash() % 10 < 8)
        .then(pl.lit("train"))
        .otherwise(pl.lit("test"))
        .alias("split")
    )
    lf.sink_parquet(out, compression="zstd")

print("Готово: все файлы со split созданы.")
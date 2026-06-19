import polars as pl
from pathlib import Path

# Папка с финальными годовыми файлами (после удаления 9999 и присоединения target)
year_files = sorted(Path("D:/nir").glob("year_*_final.parquet"))

# Какие колонки анализировать (только числовые)
# Можно задать вручную или автоматически выбрать из схемы первого файла
first_schema = pl.scan_parquet(year_files[0]).collect_schema()
num_cols = [
    c for c, t in first_schema.items()
    if t in (pl.Float64, pl.Int64, pl.Float32, pl.Int32) and c not in ("target",)
]

for f in year_files:
    year = f.stem.replace("year_", "").replace("_final", "")
    out_csv = f"profile_{year}.csv"

    lf = pl.scan_parquet(f)

    # Выражения для агрегации по классам target
    agg_exprs = []
    for col in num_cols:
        agg_exprs += [
            pl.col(col).min().alias(f"{col}_min"),
            pl.col(col).max().alias(f"{col}_max"),
            pl.col(col).mean().alias(f"{col}_mean"),
            pl.col(col).std().alias(f"{col}_std"),
            pl.col(col).null_count().alias(f"{col}_nulls"),
        ]

    profile = (
        lf.group_by("target")
        .agg(agg_exprs)
        .collect(engine="streaming")   # потоково, не загружает всё в память
    )

    profile.write_csv(out_csv, include_header=True)
    print(f"{year}: сохранён {out_csv}")
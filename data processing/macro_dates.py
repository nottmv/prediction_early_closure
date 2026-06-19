import polars as pl

MACRO = "macro_selected.parquet"
OUTPUT = "macro_selected_fixed.parquet"

macro = pl.read_parquet(MACRO)

fixed = macro.with_columns(
    # 1. Заменяем "2017-35" на "2017-W35-1" (понедельник)
    pl.col("week_start")
    .str.replace(r"^(\d{4})-(\d+)$", r"${1}-W${2}-1")
    # 2. Парсим как дату, если не получилось — null
    .str.strptime(pl.Date, "%Y-W%W-%w", strict=False)
    .alias("week_start")
)

fixed.write_parquet(OUTPUT)
print(f"Готово: {OUTPUT}")
import polars as pl

INPUT = "all_weeks_final.parquet"
OUTPUT = "all_weeks_clean.parquet"

# Колонки, которые оставляем
keep_cols = [
    "TermGroup", "AGE", "TERM", "ISONLINE", "PAYROLL_PROJECT",
    "ProductGroup", "IDINTERESTPERIOD", "PRC",
    "AMOUNTV", "CLIENTLOANAMOUNTV", "CLIENTPASSIVAMOUNTV",
    "TRANCHEINTERESTAMOUNTV",
    "SIZEGROUP", "Marketing", "DEP_MAN_ID",
    "SEGMENT", "SEX", "IDCURRENCY"
]

# Суммовые колонки для log1p
amount_cols = [
    "AMOUNTV", "CLIENTLOANAMOUNTV", "CLIENTPASSIVAMOUNTV",
    "TRANCHEINTERESTAMOUNTV"
]

lf = pl.scan_parquet(INPUT)

# Безопасно получаем список имён колонок
lf_cols = lf.collect_schema().names()

# Приводим DATE_DOK к Date: берём первые 10 символов "YYYY-MM-DD" и парсим
lf = lf.with_columns(
    pl.col("DATE_DOK").str.slice(0, 10).str.strptime(pl.Date, "%Y-%m-%d")
)

# Оставляем только нужные колонки + IDTRANCHE, DATE_DOK, target
all_needed = ["IDTRANCHE", "DATE_DOK", "target"] + keep_cols
existing = [c for c in all_needed if c in lf_cols]
lf = lf.select(existing)

# Логарифмируем суммовые признаки
for col in amount_cols:
    if col in existing:
        lf = lf.with_columns(pl.col(col).log1p().alias(col))

# Сохраняем потоково
lf.sink_parquet(OUTPUT, compression="zstd")
print(f"Готово: {OUTPUT}")
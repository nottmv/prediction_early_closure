import polars as pl
from pathlib import Path

MACRO_DIR = Path("D:/nir/processed")
OUTPUT = "macro_selected.parquet"

# 1. Основной макро-файл
macro = pl.read_csv(MACRO_DIR / "macro_statistics.csv", try_parse_dates=True)
macro = macro.select([
    pl.col("week").alias("week_start"),
    "stauka", "mosprime", "infl_6", "usd", "euro",
    "banks_rur_median", "G-MEAN"
])

# 2. Функция для загрузки ts_additional_*
def load_ts(currency, cols):
    path = MACRO_DIR / f"ts_additional_{currency}.csv"
    df = pl.read_csv(path, try_parse_dates=True)
    df = df.select([pl.col("date").alias("week_start")] +
                   [pl.col(c).alias(f"{currency}_{c}") for c in cols])
    return df

rub = load_ts("rub", ["passive_amount", "clients", "mean_age", "closed"])
usd = load_ts("usd", ["passive_amount", "closed"])
eur = load_ts("euro", ["passive_amount", "closed"])

# 3. Последовательное объединение с удалением правого week_start
final = macro.join(rub, on="week_start", how="full")
# Удаляем колонку week_start_right, если она появилась
if "week_start_right" in final.columns:
    final = final.drop("week_start_right")

final = final.join(usd, on="week_start", how="full")
if "week_start_right" in final.columns:
    final = final.drop("week_start_right")

final = final.join(eur, on="week_start", how="full")
if "week_start_right" in final.columns:
    final = final.drop("week_start_right")

# 4. Сортировка и сохранение
final.sort("week_start").write_parquet(OUTPUT)
print(f"Готово: {OUTPUT}")
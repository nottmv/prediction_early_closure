import polars as pl



import polars as pl

# Список колонок, которые мы хотим оставить (все V, макро, динамические)
keep_cols = [
    "target",
    # Основные статические и динамические
    "AMOUNTV",                 # остаток в базовой валюте
    "TRANCHEINTERESTAMOUNTV",  # проценты по траншу (базовая валюта)
    "CLIENTLOANAMOUNTV",       # кредитная нагрузка клиента (базовая валюта)
    "CLIENTPASSIVAMOUNTV",     # пассивный баланс клиента (базовая валюта)
    "TERM", "PRC", "AGE", "SIZEGROUP",
    "TermGroup", "IDINTERESTPERIOD",
    "ISONLINE", "PAYROLL_PROJECT", "ProductGroup", "Marketing",
    # Макро
    "stauka", "mosprime", "infl_6", "usd", "euro",
    "banks_rur_median", "G-MEAN",
    "rub_passive_amount", "rub_clients", "rub_mean_age", "rub_closed",
    "usd_passive_amount", "usd_closed",
    "euro_passive_amount", "euro_closed",
    # Динамические
    "weeks_to_maturity", "age_in_weeks", "balance_change_4w"
]

for fname in ["train_all.parquet", "test_all.parquet"]:
    out = fname.replace(".parquet", "_clean.parquet")
    print(f"Очищаю {fname} -> {out}")

    schema = pl.scan_parquet(fname).collect_schema()
    # Оставляем только те колонки, которые есть в файле и входят в наш список
    existing = [c for c in keep_cols if c in schema.names()]
    if "target" not in existing:
        raise ValueError(f"В файле {fname} отсутствует колонка target!")

    lf = pl.scan_parquet(fname).select(existing)
    lf.sink_parquet(out, compression="zstd")
    print(f"  Оставлено колонок: {len(existing)}")
    print(f"  Колонки: {existing}")

print("Готово: train_clean.parquet и test_clean.parquet созданы.")


for fname in ["train_all_clean.parquet", "test_all_clean.parquet"]:
    try:
        schema = pl.scan_parquet(fname).collect_schema()
        print(f"\n{'='*40}")
        print(f"Файл: {fname}")
        print(f"Колонок: {len(schema)}")
        for name, dtype in zip(schema.names(), schema.dtypes()):
            print(f"  {name}: {dtype}")
    except Exception as e:
        print(f"Ошибка при чтении {fname}: {e}")
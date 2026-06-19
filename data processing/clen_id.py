import polars as pl

# Список колонок для сохранения: все нужные числовые + IDTRANCHE + target
keep_cols = [
    "IDTRANCHE",  # <-- добавили
    "target",
    "AMOUNTV", "TRANCHEINTERESTAMOUNTV", "CLIENTLOANAMOUNTV", "CLIENTPASSIVAMOUNTV",
    "TERM", "PRC", "AGE", "SIZEGROUP", "TermGroup", "IDINTERESTPERIOD",
    "ISONLINE", "PAYROLL_PROJECT", "ProductGroup", "Marketing",
    "stauka", "mosprime", "infl_6", "usd", "euro", "banks_rur_median", "G-MEAN",
    "rub_passive_amount", "rub_clients", "rub_mean_age", "rub_closed",
    "usd_passive_amount", "usd_closed", "euro_passive_amount", "euro_closed",
    "weeks_to_maturity", "age_in_weeks", "balance_change_4w"
]

for fname in ["train_all.parquet", "test_all.parquet"]:
    out = fname.replace(".parquet", "_clean_id.parquet")
    print(f"Очищаю {fname} -> {out}")

    schema = pl.scan_parquet(fname).collect_schema()
    existing = [c for c in keep_cols if c in schema.names()]
    if "target" not in existing:
        raise ValueError(f"В файле {fname} отсутствует колонка target!")

    lf = pl.scan_parquet(fname).select(existing)
    lf.sink_parquet(out, compression="zstd")
    print(f"  Оставлено колонок: {len(existing)}, включая IDTRANCHE")

import polars as pl

for fname in ["train_all_clean.parquet", "test_all_clean.parquet"]:
    out = fname.replace(".parquet", ".csv")
    print(f"Конвертирую {fname} -> {out}")
    pl.scan_parquet(fname).sink_csv(out, include_header=True)
    print(f"  Готово: {out}")
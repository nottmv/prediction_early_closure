import duckdb

con = duckdb.connect()
con.execute("SET temp_directory='D:/nir/tmp';")
con.execute("SET memory_limit='1GB';")
con.execute("SET threads=2;")

con.execute("""
COPY (
    SELECT
        CASE
            WHEN week_start LIKE '%-%' AND length(week_start) >= 7
            THEN
                strptime(
                    split_part(week_start, '-', 1) || '-W' ||
                    lpad(split_part(week_start, '-', 2), 2, '0') || '-1',
                    '%Y-W%W-%w'
                )
            ELSE
                strptime(week_start, '%Y-%m-%d')
        END AS week_start,
        stauka, mosprime, infl_6, usd, euro, banks_rur_median, "G-MEAN",
        rub_passive_amount, rub_clients, rub_mean_age, rub_closed,
        usd_passive_amount, usd_closed,
        euro_passive_amount, euro_closed
    FROM read_parquet('macro_selected.parquet')
) TO 'macro_selected_fixed.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
""")
print("Готово: macro_selected_fixed.parquet")
con.close()
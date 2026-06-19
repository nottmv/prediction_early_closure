import duckdb
from pathlib import Path

YEAR_DIR = Path("D:/nir")
OUTPUT_DIR = Path("D:/nir/final_features")
OUTPUT_DIR.mkdir(exist_ok=True)

year_files = sorted(YEAR_DIR.glob("year_*_final.parquet"))

for f in year_files:
    year = f.stem.replace("year_", "").replace("_final", "")
    out = OUTPUT_DIR / f"final_{year}.parquet"
    if out.exists():
        print(f"{year}: уже готов, пропускаю")
        continue

    print(f"Обрабатываю {year}...")

    # Создаём соединение с лимитами памяти
    con = duckdb.connect()
    con.execute("SET temp_directory='D:/nir/tmp';")
    con.execute("SET memory_limit='1GB';")
    con.execute("SET threads=2;")
    con.execute("SET preserve_insertion_order=false;")

    con.execute(f"""
    COPY (
        WITH main AS (
            SELECT *,
                strptime(LEFT(DATE_DOK, 10), '%Y-%m-%d')::DATE AS DATE_DOK_d,
                strptime(LEFT(DATEEND, 10), '%Y-%m-%d')::DATE AS DATEEND_d
            FROM read_parquet('{f}')
        ),
        enriched AS (
            SELECT main.*,
                macro.stauka, macro.mosprime, macro.infl_6,
                macro.usd, macro.euro, macro.banks_rur_median, macro."G-MEAN",
                macro.rub_passive_amount, macro.rub_clients, macro.rub_mean_age, macro.rub_closed,
                macro.usd_passive_amount, macro.usd_closed,
                macro.euro_passive_amount, macro.euro_closed
            FROM main
            ASOF LEFT JOIN read_parquet('macro_selected_fixed.parquet') AS macro
                ON main.DATE_DOK_d >= macro.week_start
        )
        SELECT *,
            (DATEEND_d - DATE_DOK_d)::DOUBLE / 7.0 AS weeks_to_maturity,
            (DATE_DOK_d - MIN(DATE_DOK_d) OVER (PARTITION BY IDTRANCHE))::DOUBLE / 7.0 AS age_in_weeks,
            AMOUNTV - LAG(AMOUNTV, 4) OVER (PARTITION BY IDTRANCHE ORDER BY DATE_DOK_d) AS balance_change_4w
        FROM enriched
    ) TO '{out}' (FORMAT PARQUET, COMPRESSION ZSTD);
    """)

    con.close()
    print(f"{year}: готов → {out}")

print("Все года обработаны. Файлы в папке", OUTPUT_DIR)
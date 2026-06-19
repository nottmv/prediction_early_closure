import duckdb
from pathlib import Path

# Настройки
YEARLY_DIR = Path("D:/nir")
OUTPUT_DIR = Path("D:/nir")
TARGET_CSV = "tranche_target.csv"
TEMP_DIR = "D:/nir/tmp"

# Создаём временную папку
Path(TEMP_DIR).mkdir(parents=True, exist_ok=True)

# Соединяемся с DuckDB
con = duckdb.connect()
con.execute(f"SET temp_directory='{TEMP_DIR}';")
con.execute("SET memory_limit='500MB';")
con.execute("SET threads=1;")
con.execute("SET preserve_insertion_order=false;")

# Загружаем маленькую таблицу с target в DuckDB
con.execute(f"CREATE TABLE target_map AS SELECT * FROM read_csv_auto('{TARGET_CSV}');")

# Список годовых файлов
year_files = sorted(YEARLY_DIR.glob("year_*.parquet"))

for f in year_files:
    year = f.stem.replace("year_", "")
    out_parquet = OUTPUT_DIR / f"year_{year}_final.parquet"

    if out_parquet.exists():
        print(f"{year}: уже существует, пропускаю")
        continue

    print(f"Обрабатываю {year}...")

    # SQL-запрос: фильтруем, присоединяем target, сохраняем в parquet
    query = f"""
        COPY (
            SELECT main.*, 
                   COALESCE(tmap.target, 0) AS target
            FROM read_parquet('{f}') AS main
            LEFT JOIN target_map AS tmap ON main.IDTRANCHE = tmap.IDTRANCHE
            WHERE main.DATEEND != '9999-12-31'
        ) TO '{out_parquet}' (FORMAT PARQUET, COMPRESSION ZSTD);
    """
    con.execute(query)
    print(f"{year}: сохранён {out_parquet}")

print("Все года обработаны.")

# Опционально: объединяем все итоговые года в один файл (очень легковесно)
final_files = sorted(OUTPUT_DIR.glob("year_*_final.parquet"))
if final_files:
    print("Объединяю в all_weeks_final.parquet...")
    # Читаем все годовые файлы лениво и сохраняем в один
    con.execute(f"""
        COPY (
            SELECT * FROM read_parquet('{OUTPUT_DIR}/year_*_final.parquet')
        ) TO '{OUTPUT_DIR}/all_weeks_final.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);
    """)
    print("Готово: all_weeks_final.parquet")

con.close()
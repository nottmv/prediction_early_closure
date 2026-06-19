import polars as pl
from pathlib import Path

output = "tranche_profile.csv"
yearly_files = sorted(Path("D:/nir").glob("year_*.parquet"))

all_profiles = []   # сюда будем складывать DataFrame'ы за каждый год

for f in yearly_files:
    print(f"Обрабатываю {f.name}...")
    profile = (
        pl.scan_parquet(f)
        .group_by("IDTRANCHE")
        .agg([
            pl.col("DATE_DOK").min().alias("first_seen"),
            pl.col("DATE_DOK").max().alias("last_seen"),
            pl.col("DATEEND").first().alias("DATEEND"),
            pl.col("IDCLIENT").first().alias("IDCLIENT"),
            pl.len().alias("num_weeks")
        ])
        .collect(engine="streaming")
    )
    all_profiles.append(profile)
    print(f"  Добавлено {profile.height} траншей")

# Объединяем все годы в одну таблицу и сохраняем в CSV
print("Объединяю все годы и сохраняю...")
final = pl.concat(all_profiles, how="vertical")
final.write_csv(output, include_header=True)

print(f"Готово! Итоговый файл: {output}")
print(f"Всего траншей: {final.height}")
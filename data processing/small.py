import polars as pl

SAMPLE_FRAC = 0.20
SEED = 42

# Входные файлы (полные, содержат IDTRANCHE)
TRAIN_FILE = "train_all_clean_id.parquet"
TEST_FILE = "test_all_clean_id.parquet"

# Выходные файлы
TRAIN_OUT = "train_20.parquet"
TEST_OUT = "test_20.parquet"

# ---------- Обработка train ----------
print("Собираю уникальные IDTRANCHE из train...")
train_lf = pl.scan_parquet(TRAIN_FILE)

# Таблица IDTRANCHE + последний известный target (для стратификации)
id_target_train = (
    train_lf
    .group_by("IDTRANCHE")
    .agg(pl.col("target").last().alias("final_target"))
    .collect()   # очень лёгкий DataFrame (пару миллионов строк)
)
print(f"Уникальных траншей в train: {id_target_train.height}")

# Стратифицированная выборка 20% IDTRANCHE
sampled_ids_train = (
    id_target_train
    .group_by("final_target", maintain_order=True)
    .agg(pl.col("IDTRANCHE").sample(fraction=SAMPLE_FRAC, seed=SEED))
    .explode("IDTRANCHE")
    .select("IDTRANCHE")
)
print(f"Отобрано траншей для train: {sampled_ids_train.height}")

# Присоединяем все строки этих траншей из полного файла и сохраняем
print("Создаю train_20.parquet (потоково)...")
(
    train_lf
    .join(sampled_ids_train.lazy(), on="IDTRANCHE", how="inner")
    .sink_parquet(TRAIN_OUT, compression="zstd")
)
print(f"Готово: {TRAIN_OUT}")

# ---------- Обработка test ----------
print("\nСобираю уникальные IDTRANCHE из test...")
test_lf = pl.scan_parquet(TEST_FILE)

id_target_test = (
    test_lf
    .group_by("IDTRANCHE")
    .agg(pl.col("target").last().alias("final_target"))
    .collect()
)
print(f"Уникальных траншей в test: {id_target_test.height}")

# Стратифицированная выборка 20%
sampled_ids_test = (
    id_target_test
    .group_by("final_target", maintain_order=True)
    .agg(pl.col("IDTRANCHE").sample(fraction=SAMPLE_FRAC, seed=SEED))
    .explode("IDTRANCHE")
    .select("IDTRANCHE")
)
print(f"Отобрано траншей для test: {sampled_ids_test.height}")

print("Создаю test_20.parquet (потоково)...")
(
    test_lf
    .join(sampled_ids_test.lazy(), on="IDTRANCHE", how="inner")
    .sink_parquet(TEST_OUT, compression="zstd")
)
print(f"Готово: {TEST_OUT}")
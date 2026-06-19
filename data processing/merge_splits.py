import polars as pl
from pathlib import Path

# Папки с разделёнными файлами
TRAIN_DIR = Path("D:/nir/train")
TEST_DIR = Path("D:/nir/test")

# Собираем все train файлы
train_files = sorted(TRAIN_DIR.glob("train_*.parquet"))
if not train_files:
    raise FileNotFoundError("Нет train-файлов для объединения")

print(f"Объединяю {len(train_files)} train-файлов...")
pl.scan_parquet([str(f) for f in train_files]) \
  .sink_parquet("train_all.parquet", compression="zstd")
print("Готово: train_all.parquet")

# Аналогично test
test_files = sorted(TEST_DIR.glob("test_*.parquet"))
if test_files:
    print(f"Объединяю {len(test_files)} test-файлов...")
    pl.scan_parquet([str(f) for f in test_files]) \
      .sink_parquet("test_all.parquet", compression="zstd")
    print("Готово: test_all.parquet")
else:
    print("test-файлов нет, проверьте папку test")
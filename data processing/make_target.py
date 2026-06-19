import pandas as pd

# Загружаем профиль из CSV
df = pd.read_csv("tranche_profile.csv", parse_dates=["first_seen", "last_seen", "DATEEND"])

# Исключаем бесконечные даты, чтобы они не мешались
mask_inf = df["DATEEND"] == pd.Timestamp("9999-12-31")
df = df[~mask_inf]

# --- Правила для 3-х классов (как у Codex) ---

# 1. Сырое досрочное закрытие: last_seen < DATEEND - 14 дней
raw_early = df["last_seen"] < (df["DATEEND"] - pd.Timedelta(days=14))

# 2. Пролонгация: ищем для каждого клиента другой транш, стартовавший в течение 30 дней после last_seen
# Сначала подготовим для поиска таблицу с клиентами и first_seen
df_sorted = df.sort_values(["IDCLIENT", "last_seen"])
rollover_ids = set()

# Для простоты используем цикл по клиентам (4 млн строк – будет работать несколько секунд)
for client, grp in df_sorted.groupby("IDCLIENT"):
    # Транши клиента, отсортированные по last_seen
    grp = grp.sort_values("last_seen")
    tranches = grp[["IDTRANCHE", "last_seen", "first_seen"]].values
    for i in range(len(tranches)):
        id_t, last_t, _ = tranches[i]
        # проверяем, есть ли другой транш с first_seen в (last_t, last_t+30 дней]
        for j in range(len(tranches)):
            if i != j:
                _, _, first_other = tranches[j]
                if last_t < first_other <= last_t + pd.Timedelta(days=30):
                    rollover_ids.add(id_t)
                    break

df["is_rollover"] = df["IDTRANCHE"].isin(rollover_ids).astype(int)

# 3. Финальная метка: 2 - пролонгация, 1 - досрочное, 0 - остальное
df["target"] = 0
df.loc[df["is_rollover"] == 1, "target"] = 2
df.loc[(raw_early) & (df["is_rollover"] == 0), "target"] = 1

# Оставляем только IDTRANCHE и target
df[["IDTRANCHE", "target"]].to_csv("tranche_target.csv", index=False)
print("Готово: tranche_target.csv")
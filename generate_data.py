"""Builds data_raw.csv: a SIMULATED Kaspi seller order log.
These are not real Kaspi orders. Real inputs are only the tariff and rule values
(tariffs.csv, sources.csv). Everything else is an assumption listed below.
Dirt (duplicates, mixed formats, gaps, typos) is added on purpose."""
import numpy as np, pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

# category: share, median price KZT, sigma(log price), median kg, sigma(log kg)   (assumptions)
CATS = {
 "Electronics":      (0.18, 16000, 0.80, 0.8, 0.8),
 "Home appliances":  (0.10, 28000, 0.75, 6.0, 0.8),
 "Clothing & shoes": (0.20, 9500,  0.55, 0.7, 0.4),
 "Home & garden":    (0.18, 8500,  0.80, 2.5, 1.0),
 "Beauty & health":  (0.14, 5500,  0.65, 0.4, 0.5),
 "Auto goods":       (0.08, 12000, 0.85, 3.0, 1.0),
 "Pharmacy":         (0.06, 3800,  0.60, 0.3, 0.4),
 "Accessories":      (0.06, 4500,  0.75, 0.3, 0.5),
}
names = list(CATS)
shares = np.array([CATS[c][0] for c in names])

N_SELLERS, N_PER_YEAR = 300, 6000
seller_cat = rng.choice(names, N_SELLERS, p=shares / shares.sum())
seller_cost = np.clip(rng.normal(0.68, 0.06, N_SELLERS), 0.50, 0.85)   # cost of goods / price
seller_size = rng.pareto(1.5, N_SELLERS) + 1
seller_p = seller_size / seller_size.sum()

rows = []
for year in (2025, 2026):
    days = pd.date_range(f"{year}-02-03", f"{year}-06-30")   # 2025 tariff table starts 3 Feb 2025
    for i in range(N_PER_YEAR):
        s = rng.choice(N_SELLERS, p=seller_p)
        c = seller_cat[s]
        _, med, sig, kg, ksig = CATS[c]
        price = float(np.clip(rng.lognormal(np.log(med), sig), 300, 900000))
        price = int(round(price / 10) * 10)
        if rng.random() < 0.25 and price > 1000:            # "charm" prices such as 9 990
            price = int(price // 1000 * 1000 + 990)
        cost = int(round(price * np.clip(rng.normal(seller_cost[s], 0.05), 0.40, 0.95)))
        weight = round(float(np.clip(rng.lognormal(np.log(kg), ksig), 0.05, 120)), 2)
        rows.append(dict(
            order_id=f"{year}-{i+1:05d}", order_date=rng.choice(days), seller_id=f"S{s+1:03d}",
            category=c, destination=rng.choice(["city", "kazakhstan", "express"], p=[0.55, 0.37, 0.08]),
            order_value_kzt=price, cogs_kzt=cost, weight=weight,
            status=rng.choice(["issued", "cancelled"], p=[0.96, 0.04])))
df = pd.DataFrame(rows)

# ---------- dirt, added on purpose ----------
df["order_date"] = pd.to_datetime(df["order_date"])
fmt = rng.choice(["%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y"], len(df), p=[0.6, 0.25, 0.15])
df["order_date"] = [d.strftime(f) for d, f in zip(df["order_date"], fmt)]
RU = {"Electronics": "Электроника", "Home appliances": "Бытовая техника", "Clothing & shoes": "Одежда и обувь",
      "Home & garden": "Дом и сад", "Beauty & health": "Красота и здоровье", "Auto goods": "Автотовары",
      "Pharmacy": "Аптека", "Accessories": "Аксессуары"}
u = rng.random(len(df))
df["category"] = [RU[c] if x < .15 else (c.upper() + " " if x < .22 else c) for c, x in zip(df["category"], u)]
DEST = {"city": ["City", "по городу"], "kazakhstan": ["Kazakhstan", "по Казахстану"], "express": ["Express", "экспресс"]}
u = rng.random(len(df))
df["destination"] = [DEST[d][0] if x < .10 else (DEST[d][1] if x < .18 else d) for d, x in zip(df["destination"], u)]

price = df["order_value_kzt"].astype(object)
for i in np.where(rng.random(len(df)) < 0.12)[0]:
    price.iat[i] = f"{int(price.iat[i]):,}".replace(",", " ") + " ₸"
bad = rng.choice(len(df), 36, replace=False)
for k, i in enumerate(bad):
    price.iat[i] = [0, -500, 99999999][k % 3]
df["order_value_kzt"] = price

w = df["weight"].astype(object)
u = rng.random(len(df))
for i in range(len(df)):
    v = df["weight"].iat[i]
    if u[i] < .05:   w.iat[i] = np.nan                      # missing
    elif u[i] < .15: w.iat[i] = f"{int(round(v*1000))} g"   # grams
    elif u[i] < .22: w.iat[i] = str(v).replace(".", ",")    # decimal comma
    elif u[i] < .223: w.iat[i] = 9999                       # impossible
df["weight"] = w

dups = df.sample(240, random_state=SEED)
df = pd.concat([df, dups]).sample(frac=1, random_state=SEED).reset_index(drop=True)
df.to_csv("data_raw.csv", index=False)
print(df.shape)

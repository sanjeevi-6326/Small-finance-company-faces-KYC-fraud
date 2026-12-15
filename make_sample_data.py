"""Creates SAMPLE gold loan data (600 loans, 12 branches) with a few planted fraud patterns.
Everything is made up. No real person, phone number or document is used."""
import hashlib
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
N = 600
first = ["Arun", "Divya", "Karthik", "Meena", "Ravi", "Priya", "Suresh", "Lakshmi", "Vijay", "Kavitha", "Mani", "Anitha"]
last = ["Kumar", "Devi", "Raj", "Selvam", "Murugan", "Rani", "Babu", "Nair", "Pillai", "Gounder"]
rate = 8000  # sample gold price in Rs per gram of 24k (assumption)

df = pd.DataFrame({
    "loan_id": [f"L{i:04d}" for i in range(N)],
    "branch": rng.choice([f"B{b:02d}" for b in range(1, 13)], N),
    "officer": rng.choice([f"O{o:02d}" for o in range(1, 31)], N),
    "customer_id": [f"C{i:04d}" for i in range(N)],
    "customer_name": [f"{rng.choice(first)} {rng.choice(last)}" for _ in range(N)],
    "phone": rng.integers(6_000_000_000, 9_999_999_999, N).astype(str),
    "address_id": [f"A{a}" for a in rng.integers(0, 20000, N)],
    "gold_g": rng.uniform(10, 120, N).round(1),
    "purity_k": rng.choice([18, 22, 24], N, p=[.15, .8, .05]),
    "income_month": rng.integers(15000, 80000, N),
    "kyc_method": rng.choice(["paper_scan", "video_kyc", "digilocker"], N, p=[.6, .25, .15]),
    "doc_software": rng.choice(["scanner", "mobile_camera"], N, p=[.7, .3]),
    "hour": np.clip(rng.normal(13, 2.5, N).round(), 9, 18).astype(int),
    "days_since_prev_loan": rng.integers(60, 700, N),
})
df["gold_value"] = (df.gold_g * df.purity_k / 24 * rate).round()
df["loan_amount"] = (df.gold_value * rng.uniform(.55, .72, N)).round(-2)
df["doc_hash"] = [hashlib.md5(f"doc{i}".encode()).hexdigest()[:12] for i in range(N)]
df["is_fraud"] = 0

idx = rng.permutation(N)
def take(k):
    out, idx_[:] = idx_[:k], idx_[k:]
    return out
idx_ = list(idx)

for i in take(5):                       # A: same scanned document used by another customer
    j = take(1)[0]
    df.loc[i, "doc_hash"] = df.loc[j, "doc_hash"]; df.loc[i, "is_fraud"] = 1
for i in take(4):                       # B: same phone, different names
    j = take(1)[0]
    df.loc[i, "phone"] = df.loc[j, "phone"]; df.loc[i, "is_fraud"] = 1
for i in take(6):                       # C: document saved by photo-editing software
    df.loc[i, ["doc_software", "is_fraud"]] = ["photo_editor", 1]
for i in take(5):                       # D: loan far above gold value, submitted late at night
    df.loc[i, "loan_amount"] = round(df.loc[i, "gold_value"] * rng.uniform(.88, 1.0), -2)
    df.loc[i, ["hour", "is_fraud"]] = [rng.choice([21, 22, 23, 5]), 1]
for i in take(4):                       # E: repeat loans in a few days, shared address
    j = take(1)[0]
    df.loc[i, ["days_since_prev_loan", "is_fraud"]] = [rng.integers(2, 12), 1]
    df.loc[i, "address_id"] = df.loc[j, "address_id"]
for i in take(8):                       # innocent oddities, to test false alarms
    df.loc[i, "hour"] = rng.choice([20, 21, 7])
for i in take(4):
    df.loc[i, "days_since_prev_loan"] = rng.integers(10, 25)
df.to_csv("loans_sample.csv", index=False)
print(df.is_fraud.sum(), "planted fraud loans of", N)

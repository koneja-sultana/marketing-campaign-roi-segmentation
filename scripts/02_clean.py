"""Clean the raw campaign file and write data/clean/customers_clean.csv.

Decisions (each one is printed with its row count):
  * Year_Birth < 1920 dropped (impossible ages for a living customer).
  * Income > 200,000 dropped (one value of 666,666 looks like a placeholder).
  * Other income values above the IQR fence are kept but flagged (Income_Outlier).
  * Missing Income (24 rows) is imputed with the median and flagged. These customers still
    have valid campaign and spend data, so dropping them would lose information for 1% of rows.
  * Marital_Status: Alone, Absurd, YOLO -> Single (4 rows, assumption). Education: 2n Cycle -> Master.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
raw = pd.read_csv(ROOT / "data" / "raw" / "marketing_campaign.csv", sep="\t")
print("Raw shape:", raw.shape)
print("Duplicate IDs:", raw.ID.duplicated().sum(), "| fully duplicated rows:", raw.duplicated().sum())
print("Nulls:", raw.isna().sum()[raw.isna().sum() > 0].to_dict())

df = raw.copy()
n0 = len(df)
bad_age = df.Year_Birth < 1920
print(f"Drop Year_Birth < 1920: {bad_age.sum()} rows (years {sorted(df.Year_Birth[bad_age])})")
df = df[~bad_age]

bad_inc = df.Income > 200_000
print(f"Drop Income > 200,000: {bad_inc.sum()} rows (values {df.Income[bad_inc].tolist()})")
df = df[~bad_inc]

q1, q3 = df.Income.quantile([0.25, 0.75])
fence = q3 + 1.5 * (q3 - q1)
df["Income_Outlier"] = (df.Income > fence).astype(int)
print(f"IQR upper fence {fence:,.0f}: {df.Income_Outlier.sum()} rows flagged, kept")

df["Income_Imputed"] = df.Income.isna().astype(int)
med = df.Income.median()
print(f"Impute {df.Income_Imputed.sum()} missing Income with median {med:,.0f}")
df["Income"] = df.Income.fillna(med)

print("Marital before:", df.Marital_Status.value_counts().to_dict())
df["Marital_Status"] = df.Marital_Status.replace({"Alone": "Single", "Absurd": "Single", "YOLO": "Single"})
df["Education"] = df.Education.replace({"2n Cycle": "Master"})
print("Marital after:", df.Marital_Status.value_counts().to_dict())

df["Dt_Customer"] = pd.to_datetime(df.Dt_Customer, format="%d-%m-%Y")
ref = df.Dt_Customer.max()
print("Latest enrolment date (used as reference date):", ref.date())
df["Age"] = ref.year - df.Year_Birth
df["Tenure_Days"] = (ref - df.Dt_Customer).dt.days
df["Children"] = df.Kidhome + df.Teenhome
mnt = [c for c in df.columns if c.startswith("Mnt")]
df["TotalSpend"] = df[mnt].sum(axis=1)
df["TotalPurchases"] = df.NumWebPurchases + df.NumCatalogPurchases + df.NumStorePurchases  # deals are a subset, not added
df["Dt_Customer"] = df.Dt_Customer.dt.strftime("%Y-%m-%d")

# validation
assert df.ID.is_unique and df.Income.notna().all()
assert (df.Z_CostContact == 3).all() and (df.Z_Revenue == 11).all()
assert df.Age.between(18, 100).all()
print(f"Rows: {n0} -> {len(df)} (dropped {n0 - len(df)})")

cols = ["ID", "Year_Birth", "Age", "Education", "Marital_Status", "Income", "Income_Imputed", "Income_Outlier",
        "Kidhome", "Teenhome", "Children", "Dt_Customer", "Tenure_Days", "Recency"] + mnt + [
        "TotalSpend", "NumDealsPurchases", "NumWebPurchases", "NumCatalogPurchases", "NumStorePurchases",
        "TotalPurchases", "NumWebVisitsMonth", "AcceptedCmp1", "AcceptedCmp2", "AcceptedCmp3", "AcceptedCmp4",
        "AcceptedCmp5", "Response", "Complain", "Z_CostContact", "Z_Revenue"]
out = ROOT / "data" / "clean" / "customers_clean.csv"
df[cols].sort_values("ID").to_csv(out, index=False)
print("Wrote", out, df[cols].shape)

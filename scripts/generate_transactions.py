
import pandas as pd
import numpy as np
from pathlib import Path

# ---------------------------------------
# 1. Project configuration
# ---------------------------------------

NUM_TRANSACTIONS = 10_000
RANDOM_SEED = 42

rng = np.random.default_rng(RANDOM_SEED)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------
# 2. Generate transaction identifiers
# ---------------------------------------

transaction_ids = [
    f"TXN{i:06d}" for i in range(1, NUM_TRANSACTIONS + 1)
]

sender_ids = rng.choice(
    [f"USER{i:04d}" for i in range(1, 2001)],
    size=NUM_TRANSACTIONS
)

receiver_ids = rng.choice(
    [f"MERCHANT{i:04d}" for i in range(1, 501)],
    size=NUM_TRANSACTIONS
)

# ---------------------------------------
# 3. Generate transaction timestamps
# ---------------------------------------

start_date = pd.Timestamp("2026-11-17")
end_date = pd.Timestamp("2026-12-17")

random_seconds = rng.integers(
    0,
    int((end_date - start_date).total_seconds()),
    size=NUM_TRANSACTIONS
)

timestamps = start_date + pd.to_timedelta(
    random_seconds, unit="s"
)

# ---------------------------------------
# 4. Generate transaction amounts
# ---------------------------------------

amounts = np.round(
    rng.lognormal(mean=5.0, sigma=1.0, size=NUM_TRANSACTIONS),
    2
)

# Keep amounts within a reasonable synthetic range
amounts = np.clip(amounts, 10, 100000)

# ---------------------------------------
# 5. Generate transaction attributes
# ---------------------------------------

merchant_categories = rng.choice(
    ["Grocery", "Food", "Travel", "Shopping",
     "Healthcare", "Utilities", "Entertainment"],
    size=NUM_TRANSACTIONS
)

cities = rng.choice(
    ["Delhi", "Mumbai", "Bengaluru", "Hyderabad",
     "Pune", "Jaipur", "Chennai", "Noida"],
    size=NUM_TRANSACTIONS
)

payment_methods = rng.choice(
    ["UPI"],
    size=NUM_TRANSACTIONS
)

statuses = rng.choice(
    ["SUCCESS", "FAILED", "PENDING"],
    size=NUM_TRANSACTIONS,
    p=[0.90, 0.07, 0.03]
)

device_types = rng.choice(
    ["Android", "iOS", "Web"],
    size=NUM_TRANSACTIONS,
    p=[0.70, 0.20, 0.10]
)

# ---------------------------------------
# 6. Create Pandas DataFrame
# ---------------------------------------

df = pd.DataFrame({
    "transaction_id": transaction_ids,
    "transaction_timestamp": timestamps,
    "sender_id": sender_ids,
    "receiver_id": receiver_ids,
    "amount": amounts,
    "merchant_category": merchant_categories,
    "city": cities,
    "payment_method": payment_methods,
    "status": statuses,
    "device_type": device_types
})

# ---------------------------------------
# 7. Generate simulated risk labels
# ---------------------------------------

transaction_hour = df["transaction_timestamp"].dt.hour

high_risk = (
    (df["amount"] >= 25000) |
    ((transaction_hour >= 0) & (transaction_hour < 5)) |
    (df["status"] == "FAILED")
)

df["risk_label"] = np.where(
    high_risk, "HIGH", "LOW"
)

# ---------------------------------------
# 8. Save dataset as CSV
# ---------------------------------------

output_file = DATA_DIR / "upi_transactions.csv"

df.to_csv(output_file, index=False)

# ---------------------------------------
# 9. Display validation results
# ---------------------------------------

print("\nFIN SIGHT AI - DATA GENERATION COMPLETE")
print("-" * 45)

print("Total transactions:", len(df))
print("Unique transaction IDs:", df["transaction_id"].nunique())
print("Duplicate rows:", df.duplicated().sum())
print("Missing values:", df.isnull().sum().sum())

print("\nTransaction status distribution:")
print(df["status"].value_counts())

print("\nRisk label distribution:")
print(df["risk_label"].value_counts())

print("\nFirst 5 transactions:")
print(df.head())

print("\nDataset saved at:")
print(output_file)

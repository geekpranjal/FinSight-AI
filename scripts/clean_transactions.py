
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "upi_transactions.csv"

OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SILVER_FILE = OUTPUT_DIR / "silver_transactions.parquet"
QUARANTINE_FILE = OUTPUT_DIR / "rejected_transactions.csv"

# ==========================================
# 2. READ BRONZE DATA
# ==========================================

print("Starting FinSight AI ETL Pipeline...")

df = pd.read_csv(INPUT_FILE)

initial_count = len(df)

print(f"Bronze records loaded: {initial_count}")

# ==========================================
# 3. DEFINE REQUIRED COLUMNS
# ==========================================

required_columns = [
    "transaction_id",
    "transaction_timestamp",
    "sender_id",
    "receiver_id",
    "amount",
    "merchant_category",
    "city",
    "payment_method",
    "status",
    "device_type",
    "risk_label"
]

missing_columns = set(required_columns) - set(df.columns)

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

df = df[required_columns].copy()

# ==========================================
# 4. STANDARDIZE DATA
# ==========================================

df["transaction_id"] = (
    df["transaction_id"].astype("string").str.strip()
)

df["sender_id"] = df["sender_id"].astype("string").str.strip()
df["receiver_id"] = df["receiver_id"].astype("string").str.strip()

for column in [
    "merchant_category",
    "city",
    "payment_method",
    "status",
    "device_type",
    "risk_label"
]:
    df[column] = (
        df[column].astype("string").str.strip().str.upper()
    )

df["amount"] = pd.to_numeric(
    df["amount"], errors="coerce"
)

df["transaction_timestamp"] = pd.to_datetime(
    df["transaction_timestamp"], errors="coerce"
)

# ==========================================
# 5. IDENTIFY INVALID RECORDS
# ==========================================

invalid_mask = (
    df["transaction_id"].isna()
    | df["transaction_id"].eq("")
    | df["sender_id"].isna()
    | df["sender_id"].eq("")
    | df["receiver_id"].isna()
    | df["receiver_id"].eq("")
    | df["transaction_timestamp"].isna()
    | df["amount"].isna()
    | (df["amount"] <= 0)
    | (df["amount"] > 100000)
    | (~df["status"].isin(["SUCCESS", "FAILED", "PENDING"]))
    | (~df["payment_method"].eq("UPI"))
    | (~df["risk_label"].isin(["HIGH", "LOW"]))
)

# Mark duplicate transaction IDs after the first occurrence
duplicate_mask = df["transaction_id"].duplicated(keep="first")

invalid_mask = invalid_mask | duplicate_mask

# ==========================================
# 6. SPLIT VALID AND REJECTED RECORDS
# ==========================================

valid_df = df.loc[~invalid_mask].copy()

rejected_df = df.loc[invalid_mask].copy()

# ==========================================
# 7. ADD ANALYTICAL COLUMNS
# ==========================================

valid_df["transaction_date"] = (
    valid_df["transaction_timestamp"].dt.date
)

valid_df["transaction_hour"] = (
    valid_df["transaction_timestamp"].dt.hour
)

valid_df["amount"] = valid_df["amount"].round(2)

# ==========================================
# 8. SAVE SILVER DATA AS PARQUET
# ==========================================

valid_df.to_parquet(
    SILVER_FILE,
    engine="pyarrow",
    compression="snappy",
    index=False
)

# ==========================================
# 9. SAVE REJECTED RECORDS
# ==========================================

if not rejected_df.empty:
    rejected_df.to_csv(
        QUARANTINE_FILE,
        index=False
    )

# ==========================================
# 10. FINAL REPORT
# ==========================================

print("\n========== ETL REPORT ==========")

print("Bronze records:", initial_count)
print("Valid Silver records:", len(valid_df))
print("Rejected records:", len(rejected_df))
print("Duplicate transaction IDs:", duplicate_mask.sum())

print("\nSilver dataset columns:")
print(valid_df.columns.tolist())

print("\nSilver dataset preview:")
print(valid_df.head())

print("\nSilver file saved at:")
print(SILVER_FILE)

if not rejected_df.empty:
    print("\nRejected records saved at:")
    print(QUARANTINE_FILE)

print("\nETL PIPELINE COMPLETED SUCCESSFULLY!")

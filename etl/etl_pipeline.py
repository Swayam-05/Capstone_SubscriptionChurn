import pandas as pd
import numpy as np
import os

# ---------------- SETUP PATHS ----------------

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
RAW_DIR = os.path.join(BASE_DIR, "raw")
DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)

print("Loading files...")

users = pd.read_csv(os.path.join(RAW_DIR, "users.csv"))
plans = pd.read_csv(os.path.join(RAW_DIR, "plans.csv"))
subscriptions = pd.read_csv(os.path.join(RAW_DIR, "subscriptions.csv"))
payments = pd.read_csv(os.path.join(RAW_DIR, "payments.csv"))
usage = pd.read_csv(os.path.join(RAW_DIR, "usage_daily.csv"))

print("Files loaded!")

# ---------------- CLEANING ----------------

users.drop_duplicates(subset=["user_id"], inplace=True)
subscriptions.drop_duplicates(inplace=True)
payments.drop_duplicates(inplace=True)
usage.drop_duplicates(inplace=True)

# Convert date columns
for df in [users, subscriptions, payments, usage]:
    for col in df.columns:
        if "date" in col.lower():
            df[col] = pd.to_datetime(df[col], errors="coerce")

print("Cleaning complete!")

# ==========================================================
# 1 BUILD dim_users_enriched.csv
# ==========================================================

# Latest subscription per user
subscriptions = subscriptions.sort_values("start_date")
latest_sub = subscriptions.groupby("user_id").tail(1)

latest_sub["tenure_days"] = (
    latest_sub["end_date"] - latest_sub["start_date"]
).dt.days

# Lifetime paid months
payments["year_month"] = payments["payment_date"].dt.to_period("M")
paid_months = payments.groupby("user_id")["year_month"].nunique().reset_index()
paid_months.rename(columns={"year_month": "lifetime_paid_months"}, inplace=True)

# Last active date
last_active = usage.groupby("user_id")["date"].max().reset_index()
last_active.rename(columns={"date": "last_active_date"}, inplace=True)

# Engagement band
usage_summary = usage.groupby("user_id")["date"].nunique().reset_index()
usage_summary.rename(columns={"date": "total_active_days"}, inplace=True)

usage_summary["engagement_band"] = pd.cut(
    usage_summary["total_active_days"],
    bins=[0, 30, 90, 180, 9999],
    labels=["Low", "Medium", "High", "Very High"]
)

# Merge all
dim_users = users.merge(
    latest_sub[["user_id", "tenure_days"]],
    on="user_id",
    how="left"
)

dim_users = dim_users.merge(paid_months, on="user_id", how="left")
dim_users = dim_users.merge(last_active, on="user_id", how="left")
dim_users = dim_users.merge(
    usage_summary[["user_id", "engagement_band"]],
    on="user_id",
    how="left"
)

# Fill numeric nulls
numeric_cols = dim_users.select_dtypes(include=["number"]).columns
dim_users[numeric_cols] = dim_users[numeric_cols].fillna(0)

dim_users.to_csv(os.path.join(DATA_DIR, "dim_users_enriched.csv"), index=False)

print("dim_users_enriched.csv created")

# ==========================================================
# 2 BUILD fact_user_weekly.csv
# ==========================================================

usage["week_start"] = usage["date"].dt.to_period("W").apply(lambda r: r.start_time)

weekly_usage = usage.groupby(["user_id", "week_start"]).agg(
    active_days_week=("date", "nunique")
).reset_index()

# Weekly payment attempts
payments["week_start"] = payments["payment_date"].dt.to_period("W").apply(lambda r: r.start_time)

payments["failure_flag"] = payments["payment_status"].str.lower().apply(
    lambda x: 1 if x != "success" else 0
)

weekly_payments = payments.groupby(["user_id", "week_start"]).agg(
    payment_attempts_week=("payment_id", "count"),
    payment_failures_week=("failure_flag", "sum")
).reset_index()

# Merge weekly usage + payments
fact_weekly = weekly_usage.merge(
    weekly_payments,
    on=["user_id", "week_start"],
    how="left"
)

fact_weekly.fillna(0, inplace=True)

fact_weekly.to_csv(os.path.join(DATA_DIR, "fact_user_weekly.csv"), index=False)

print("fact_user_weekly.csv created")

# ==========================================================
# 3 BUILD model_churn_dataset.csv (FULL VERSION)
# ==========================================================

# Define as_of_date as last date in usage data
as_of_date = usage["date"].max() - pd.Timedelta(days=30)

# Feature window: last 28 days
feature_start = as_of_date - pd.Timedelta(days=28)

# Recent usage
recent_usage = usage[
    (usage["date"] >= feature_start) &
    (usage["date"] <= as_of_date)
]

usage_features = recent_usage.groupby("user_id").agg(
    active_days_28=("date", "nunique"),
    last_activity=("date", "max")
).reset_index()

# Days since last activity
usage_features["days_since_last_activity"] = (
    as_of_date - usage_features["last_activity"]
).dt.days

# Payment failures in last 28 days
recent_payments = payments[
    (payments["payment_date"] >= feature_start) &
    (payments["payment_date"] <= as_of_date)
]

payment_features = recent_payments.groupby("user_id").agg(
    payment_failures_28=("failure_flag", "sum")
).reset_index()

# Trend feature (last 7 days vs previous 21 days)
last7 = usage[
    (usage["date"] >= as_of_date - pd.Timedelta(days=7)) &
    (usage["date"] <= as_of_date)
]

prev21 = usage[
    (usage["date"] >= feature_start) &
    (usage["date"] < as_of_date - pd.Timedelta(days=7))
]

last7_days = last7.groupby("user_id")["date"].nunique().reset_index()
last7_days.rename(columns={"date": "active_days_7"}, inplace=True)

prev21_days = prev21.groupby("user_id")["date"].nunique().reset_index()
prev21_days.rename(columns={"date": "active_days_prev21"}, inplace=True)

trend = last7_days.merge(prev21_days, on="user_id", how="left")
trend["usage_trend"] = trend["active_days_7"] - (
    trend["active_days_prev21"] / 3
)

# Build base model dataset
latest_sub["churn_flag"] = latest_sub["status"].str.lower().apply(
    lambda x: 1 if x == "cancelled" else 0
)

model_df = dim_users.merge(
    latest_sub[["user_id", "churn_flag"]],
    on="user_id",
    how="left"
)

model_df = model_df.merge(usage_features, on="user_id", how="left")
model_df = model_df.merge(payment_features, on="user_id", how="left")
model_df = model_df.merge(trend[["user_id", "usage_trend"]], on="user_id", how="left")

# Fill numeric nulls
numeric_cols = model_df.select_dtypes(include=["number"]).columns
model_df[numeric_cols] = model_df[numeric_cols].fillna(0)

model_df["as_of_date"] = as_of_date

# ----------------------------------------------
# Create forward-looking 14-day churn label
# ----------------------------------------------

# Ensure cancel_date exists
subscriptions["cancel_date"] = pd.to_datetime(subscriptions["cancel_date"], errors="coerce")

# Merge cancel_date into model_df
model_df = model_df.merge(
    latest_sub[["user_id", "cancel_date"]],
    on="user_id",
    how="left"
)

# Create 14-day label
model_df["will_churn_14d"] = np.where(
    (model_df["cancel_date"].notna()) &
    (model_df["cancel_date"] > as_of_date) &
    (model_df["cancel_date"] <= as_of_date + pd.Timedelta(days=14)),
    1,
    0
)
model_df.to_csv(os.path.join(DATA_DIR, "model_churn_dataset.csv"), index=False)

print("model_churn_dataset.csv created (FULL VERSION)")
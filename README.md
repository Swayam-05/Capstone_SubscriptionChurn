# 📊 Subscription Churn Prediction & Retention Intelligence System

## 🔍 Project Overview

This project builds an end-to-end churn analytics and prediction system for a subscription-based platform.

It includes:

- Full ETL pipeline
- Cohort & segment churn analysis
- Driver diagnostics
- Forward-looking 14-day churn prediction model
- Revenue-at-risk estimation
- Retention strategy & impact simulation
- Executive-ready dashboard

The goal is to move from descriptive churn reporting to actionable churn prevention.

---

# 🎯 Business Objective

To identify users likely to churn in the next 14 days and estimate revenue at risk, enabling targeted retention interventions.

Key questions addressed:

- What drives churn?
- Which segments churn the most?
- How much revenue is at risk?
- Who should we target?
- What is the expected ROI of retention campaigns?

---

# 🗂 Dataset Overview

Data sources:

- users.csv
- subscriptions.csv
- plans.csv
- payments.csv
- usage_daily.csv
- campaign_touchpoints.csv

Total Users: 2,500  
Observation Window: ~7 months  

---

# 🏗 ETL Architecture

The ETL pipeline creates three curated datasets:

## 1️⃣ dim_users_enriched.csv

Includes:

- tenure_days  
- lifetime_paid_months  
- last_active_date  
- engagement_band  
- demographic & subscription attributes  

---

## 2️⃣ fact_user_weekly.csv

Weekly user-level signals:

- active_days_week  
- payment_attempts_week  
- payment_failures_week  

---

## 3️⃣ model_churn_dataset.csv

Forward-looking modeling dataset with:

- active_days_28  
- days_since_last_activity  
- payment_failures_28  
- usage_trend  
- will_churn_14d (target label)  
- as_of_date  

The model simulates production prediction using a backtesting setup (as_of_date shifted 30 days back).

---

# 📊 Churn & Retention Analysis

## Overall Historical Churn Rate
19.04%

## 14-Day Forward Churn Rate
3.24%

---

## 🔥 Top Churn Drivers (Segment Analysis)

### Tenure Band
- 0–30 days churn: 48.6%
- Early lifecycle drives 34.7% of total churn

### Engagement Band
- Low engagement churn: 24.7%

### Plan Price
- ₹299 plan churn: 21.4%
- Premium plan churn: 12.7%

---

## 📈 Cohort Retention

Cohort analysis reveals steep drop-off in first month, confirming onboarding friction.

---

# 🤖 Machine Learning Model

## Model Type
XGBoost Classifier

## Target
will_churn_14d

## Feature Set
- tenure_days
- lifetime_paid_months
- active_days_28
- days_since_last_activity
- payment_failures_28
- usage_trend

## Evaluation Strategy
- Backtesting simulation
- Stratified train-test split

## Performance

Forward 14-Day ROC-AUC: 0.928

This indicates strong ability to rank churn risk before cancellation occurs.

---

# 🚨 Risk Segmentation (14-Day)

| Risk Band | Users |
|-----------|--------|
| High Risk | 17 |
| Medium Risk | 6 |
| Low Risk | 2,477 |

High-risk users represent:

₹7,583 revenue at risk over next 14 days.

---

# 💰 Revenue Impact Simulation

Assuming retention uplift:

| Scenario | Users Saved | Revenue Saved (14d) |
|----------|------------|---------------------|
| 20% | 3 | ₹1,300 |
| 30% | 5 | ₹2,230 |
| 40% | 7 | ₹3,100 |

Annualized projection (30% uplift):  
~₹58,000 per year.

---

# 🎯 Retention Strategy

### 1️⃣ Onboarding Optimization
Target: 0–30 day users  
- Guided onboarding
- Milestone emails
- Feature discovery nudges  

### 2️⃣ Engagement Recovery
Target: Users with declining usage_trend  
- Personalized recommendations
- Push notifications
- Weekly summaries  

### 3️⃣ Renewal & Payment Nudges
Target: Users with payment failures  
- Pre-renewal reminders
- Retry automation
- Limited-time incentives  

---

# 📊 Dashboard Structure

The Excel dashboard includes 4 structured views:

1. Executive Summary  
2. Cohorts & Segments  
3. Driver Diagnostics  
4. Model & Targeting  

---

# 🛠 Tech Stack

- Python  
- Pandas  
- NumPy  
- XGBoost  
- Scikit-learn  
- Matplotlib / Seaborn  
- Excel  

---

# 📁 Project Structure

subscription-churn-project  
│  
├── raw/  
├── data/  
├── etl/  
│   └── etl_pipeline.py  
├── notebooks/  
│   └── churn_model.ipynb  
├── dashboard/  
│   └── churn_dashboard.xlsx  
├── presentation/  
│   └── churn_presentation.pdf  
└── README.md  

---

# 🚀 Key Learnings

- Early tenure is the strongest churn driver.
- Engagement decline is a powerful early warning signal.
- Forward-looking churn modeling requires time-based simulation.
- Revenue-at-risk framing makes ML actionable for business stakeholders.
- High ROC on historical data ≠ production-ready model.

---

# 🧠 Conclusion

This project demonstrates a full churn intelligence system:

- Data engineering
- Exploratory analytics
- Cohort analysis
- Predictive modeling
- Risk segmentation
- Financial impact estimation
- Retention strategy design

It moves beyond academic modeling into production-oriented churn prevention analytics.
# Data Dictionary

## Synthetic Credit Card Transaction Dataset

This document describes all features in the generated synthetic credit card transaction dataset for fraud detection model training.

---

## Table of Contents

1. [Primary Features](#primary-features)
2. [Customer Demographics](#customer-demographics)
3. [Transaction Context](#transaction-context)
4. [Derived Features](#derived-features)
5. [Target Variable](#target-variable)
6. [Fraud Scenario Types](#fraud-scenario-types)

---

## Primary Features

### transaction_id
- **Type:** String
- **Format:** `TXN_XXXXXXXXXX`
- **Description:** Unique identifier for each transaction
- **Example:** `TXN_0000012345`
- **Null Values:** No

### timestamp
- **Type:** Datetime
- **Format:** ISO 8601 (YYYY-MM-DD HH:MM:SS)
- **Description:** Date and time when the transaction occurred
- **Example:** `2023-06-15 14:23:45`
- **Null Values:** No

### amount
- **Type:** Float
- **Unit:** USD
- **Range:** $0.01 - $10,000.00
- **Description:** Transaction amount in US dollars
- **Distribution:**
  - Legitimate: Log-normal (mean ~$85, std ~$150)
  - Fraud: Higher amounts (mean ~$450, std ~$800)
- **Null Values:** No

### merchant_id
- **Type:** String
- **Format:** `MER_XXX_XXXXX`
- **Description:** Unique identifier for the merchant
- **Example:** `MER_GRO_45123`
- **Null Values:** No

### merchant_category
- **Type:** String (Categorical)
- **Values:**
  - Grocery
  - Gas Station
  - Restaurant
  - Online Retail
  - Electronics
  - Clothing
  - Entertainment
  - Travel
  - Healthcare
  - Utilities
  - Home Improvement
  - Jewelry
  - Automotive
  - Education
  - Subscription Services
- **Description:** Category of merchant where transaction occurred
- **Null Values:** No

### response_code
- **Type:** String (Categorical)
- **Values:** `APPROVED`, `DECLINED`
- **Description:** Transaction authorization status
- **Distribution:** ~95% approved for legitimate, varies for fraud
- **Null Values:** No

---

## Customer Demographics

### customer_id
- **Type:** String
- **Format:** `CUST_XXXXXXXX`
- **Description:** Unique anonymized customer identifier
- **Example:** `CUST_00001234`
- **Null Values:** No

### age_group
- **Type:** String (Categorical)
- **Values:** `18-25`, `26-35`, `36-45`, `46-55`, `56-65`, `65+`
- **Description:** Customer age range
- **Distribution:**
  - 18-25: 15%
  - 26-35: 25%
  - 36-45: 25%
  - 46-55: 20%
  - 56-65: 10%
  - 65+: 5%
- **Null Values:** No

### account_age_months
- **Type:** Integer
- **Range:** 1 - 240 months (0-20 years)
- **Description:** Age of customer's account in months
- **Null Values:** No

### card_hash
- **Type:** String
- **Format:** 16-character hexadecimal
- **Description:** Anonymized hash of card number (not reversible)
- **Example:** `a1b2c3d4e5f67890`
- **Privacy:** Completely synthetic, no real card data
- **Null Values:** No

### card_type
- **Type:** String (Categorical)
- **Values:** `Visa`, `Mastercard`, `American Express`, `Discover`
- **Description:** Type of credit card
- **Null Values:** No

---

## Transaction Context

### transaction_type
- **Type:** String (Categorical)
- **Values:** `online`, `in_person`
- **Description:** Transaction channel
- **Distribution:** ~35% online, ~65% in-person
- **Null Values:** No

### transaction_state
- **Type:** String
- **Format:** 2-letter US state code
- **Description:** US state where transaction occurred
- **Example:** `CA`, `NY`, `TX`
- **Null Values:** No (uses 'N/A' for non-US)

### transaction_country
- **Type:** String
- **Format:** 2-letter ISO country code
- **Values:** `US`, `CA`, `GB`, `DE`, `FR`, `AU`, `JP`
- **Description:** Country where transaction occurred
- **Null Values:** No

### device_fingerprint
- **Type:** String
- **Format:** 16-character hexadecimal hash
- **Description:** Anonymized hash of device used for transaction
- **Example:** `1a2b3c4d5e6f7890`
- **Use Case:** Detect device changes, account takeover
- **Null Values:** Yes (~1% missing)

### ip_address
- **Type:** String
- **Format:** IPv4 address
- **Description:** Synthetic IP address for transaction
- **Example:** `192.168.1.100`
- **Privacy:** Completely synthetic, not real IPs
- **Use Case:** Geolocation, velocity checks
- **Null Values:** Yes (~1% missing)

---

## Derived Features

These features are automatically calculated during data generation to aid in fraud detection.

### hour
- **Type:** Integer
- **Range:** 0-23
- **Description:** Hour of day when transaction occurred
- **Use Case:** Detect time-based anomalies
- **Null Values:** No

### day_of_week
- **Type:** Integer
- **Range:** 0-6 (Monday=0, Sunday=6)
- **Description:** Day of week for transaction
- **Null Values:** No

### is_weekend
- **Type:** Integer (Binary)
- **Values:** 0 (weekday), 1 (weekend)
- **Description:** Whether transaction occurred on weekend
- **Null Values:** No

### is_night
- **Type:** Integer (Binary)
- **Values:** 0 (day), 1 (night)
- **Description:** Whether transaction occurred during night hours (10 PM - 6 AM)
- **Use Case:** Unusual hour detection
- **Null Values:** No

### amount_log
- **Type:** Float
- **Description:** Natural log transformation of amount (log1p)
- **Use Case:** Normalize skewed amount distribution
- **Null Values:** No

### customer_avg_amount
- **Type:** Float
- **Description:** Customer's average transaction amount (historical)
- **Use Case:** Baseline for amount deviation
- **Null Values:** No

### customer_std_amount
- **Type:** Float
- **Description:** Standard deviation of customer's transaction amounts
- **Use Case:** Measure customer spending volatility
- **Null Values:** No

### customer_txn_count
- **Type:** Integer
- **Description:** Total number of transactions for this customer
- **Use Case:** Customer activity level
- **Null Values:** No

### customer_unique_merchants
- **Type:** Integer
- **Description:** Number of unique merchants customer has used
- **Use Case:** Spending pattern diversity
- **Null Values:** No

### amount_deviation
- **Type:** Float
- **Description:** Z-score of transaction amount vs customer's average
- **Formula:** `(amount - customer_avg_amount) / (customer_std_amount + 1)`
- **Use Case:** Detect unusual amounts for customer
- **Null Values:** No

### txn_count_24h
- **Type:** Integer
- **Description:** Number of transactions in previous 24 hours for customer
- **Use Case:** Velocity checks, rapid transaction detection
- **Null Values:** No

### is_foreign_state
- **Type:** Integer (Binary)
- **Values:** 0 (home state), 1 (different state)
- **Description:** Whether transaction occurred outside customer's home state
- **Use Case:** Geographic anomaly detection
- **Null Values:** No

### merchant_risk_score
- **Type:** Integer (Binary)
- **Values:** 0 (normal), 1 (high-risk)
- **Description:** Binary risk score for merchant category
- **High-Risk Categories:** Electronics, Jewelry, Online Retail
- **Use Case:** Category-based risk assessment
- **Null Values:** No

---

## Target Variable

### is_fraud
- **Type:** Integer (Binary)
- **Values:**
  - 0: Legitimate transaction
  - 1: Fraudulent transaction
- **Description:** Ground truth label for fraud detection
- **Distribution:** ~0.1-0.5% fraud (configurable)
- **Use Case:** Training target for supervised learning models
- **Null Values:** No

---

## Fraud Scenario Types

The dataset includes 9 distinct fraud patterns:

### 1. Card-Not-Present Fraud (25%)
- **Characteristics:**
  - Online transactions
  - Foreign locations
  - Higher amounts
  - Different devices
- **Red Flags:** Online + foreign country + high amount

### 2. Card Cloning/Skimming (20%)
- **Characteristics:**
  - In-person transactions
  - Gas stations, ATMs
  - Same geographic area
  - Multiple small transactions
- **Red Flags:** Multiple in-person + new device + same area

### 3. Account Takeover (15%)
- **Characteristics:**
  - Burst of transactions
  - New device fingerprint
  - Mixed online/in-person
  - Escalating amounts
- **Red Flags:** High velocity + new device + escalating amounts

### 4. Friendly Fraud (10%)
- **Characteristics:**
  - Legitimate-looking
  - Customer's device
  - Customer's location
  - Online retail/subscriptions
- **Red Flags:** Hard to detect, appears normal

### 5. Amount Manipulation (10%)
- **Characteristics:**
  - Suspicious amounts ($999.99, $1999.99)
  - Just below authorization limits
  - Round or patterned amounts
- **Red Flags:** Unusual round amounts

### 6. Geographic Anomaly (10%)
- **Characteristics:**
  - Impossible travel patterns
  - Multiple distant locations
  - Short time intervals
- **Red Flags:** High geographic velocity

### 7. Time Anomaly (5%)
- **Characteristics:**
  - Transactions at 2-6 AM
  - Unusual for customer
  - Often higher amounts
- **Red Flags:** Night hours + high amount

### 8. Merchant Category Mismatch (3%)
- **Characteristics:**
  - Unusual category for customer
  - High-risk categories
  - Never used before
- **Red Flags:** New category + high-risk + high amount

### 9. Multiple Declined Attempts (2%)
- **Characteristics:**
  - Several declined transactions
  - Rapid succession
  - Testing limits
  - Final approval
- **Red Flags:** Multiple declines + rapid + then approval

---

## Data Quality Considerations

### Missing Values
- ~1% missing rate in optional fields (device_fingerprint, ip_address)
- Reflects real-world data collection issues

### Noise
- ~2% noise in numeric features
- Small random variations in amounts
- Reflects measurement/rounding errors

### Class Imbalance
- Fraud rate: 0.1-0.5% (configurable)
- Reflects real-world distribution
- Requires appropriate handling in modeling

---

## Usage Notes

1. **Privacy Compliance:** All data is completely synthetic. No real customer information is used.

2. **Model Training:** Use stratified sampling to maintain fraud rate in train/test splits.

3. **Feature Engineering:** Derived features are included but additional feature engineering may improve model performance.

4. **Temporal Aspects:** Data is sorted by timestamp. Use time-based splits for realistic evaluation.

5. **Reproducibility:** All data generation uses configurable random seed for reproducibility.

---

## Schema Summary

| Feature | Type | Nullable | Key |
|---------|------|----------|-----|
| transaction_id | String | No | Primary |
| customer_id | String | No | Foreign |
| card_hash | String | No | - |
| card_type | String | No | - |
| timestamp | Datetime | No | - |
| amount | Float | No | - |
| merchant_id | String | No | - |
| merchant_category | String | No | - |
| transaction_type | String | No | - |
| transaction_state | String | No | - |
| transaction_country | String | No | - |
| device_fingerprint | String | Yes | - |
| ip_address | String | Yes | - |
| response_code | String | No | - |
| age_group | String | No | - |
| account_age_months | Integer | No | - |
| hour | Integer | No | Derived |
| day_of_week | Integer | No | Derived |
| is_weekend | Integer | No | Derived |
| is_night | Integer | No | Derived |
| amount_log | Float | No | Derived |
| customer_avg_amount | Float | No | Derived |
| customer_std_amount | Float | No | Derived |
| customer_txn_count | Integer | No | Derived |
| customer_unique_merchants | Integer | No | Derived |
| amount_deviation | Float | No | Derived |
| txn_count_24h | Integer | No | Derived |
| is_foreign_state | Integer | No | Derived |
| merchant_risk_score | Integer | No | Derived |
| is_fraud | Integer | No | Target |

---

**Generated by:** Synthetic Credit Card Fraud Detection Data Generator v1.0.0
**Last Updated:** 2025-11-13

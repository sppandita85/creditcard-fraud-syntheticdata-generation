# Synthetic Credit Card Fraud Detection Data Generator

A comprehensive Python application for generating realistic synthetic credit card transaction data with fraud patterns for training fraud detection models.

## Overview

This tool generates high-quality synthetic transaction data that mirrors real-world credit card fraud patterns while maintaining complete privacy compliance. The generated dataset includes:

- **100,000+ transactions** with realistic distributions
- **Multiple fraud scenario patterns** (9 distinct types)
- **Rich feature set** (30+ features including derived features)
- **Realistic fraud rate** (~0.1-0.5%, configurable)
- **Complete synthetic data** - no real customer information

## Features

### Transaction Data
- Transaction ID, timestamp, amount, merchant details
- Customer demographics (age group, account age, spending patterns)
- Card details (anonymized card type, issuer category)
- Transaction context (online/in-person, device fingerprint, IP geolocation)

### Fraud Scenario Patterns

The generator implements 9 distinct fraud patterns:

1. **Card-Not-Present Fraud (25%)** - Online transactions from foreign locations
2. **Card Cloning/Skimming (20%)** - Physical card compromise scenarios
3. **Account Takeover (15%)** - Compromised account with burst transactions
4. **Friendly Fraud (10%)** - Chargeback abuse patterns
5. **Amount Manipulation (10%)** - Suspicious amount patterns
6. **Geographic Anomaly (10%)** - Impossible travel/velocity patterns
7. **Time Anomaly (5%)** - Unusual transaction hours
8. **Merchant Category Mismatch (3%)** - Unusual merchant categories
9. **Multiple Declined Attempts (2%)** - Card testing patterns

### Data Quality Features
- Realistic class imbalance (configurable fraud rate)
- Missing values (~1% in optional fields)
- Noise injection (~2% in numeric features)
- Reproducible with random seed
- Multiple output formats (CSV, Parquet, JSON)

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/creditcard-fraud-syntheticdata-generation.git
cd creditcard-fraud-syntheticdata-generation
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Verify installation:**
```bash
python generate_data.py --help
```

## Quick Start

### Generate Default Dataset

Generate 100,000 transactions with default settings:

```bash
python generate_data.py
```

This will create:
- `data/transactions_YYYYMMDD_HHMMSS.csv`
- `data/transactions_YYYYMMDD_HHMMSS.parquet`
- `data/metadata_YYYYMMDD_HHMMSS.json`
- `data/samples/sample_1000.csv` (first 1000 rows)

### Generate Custom Dataset

Generate 50,000 transactions with 0.5% fraud rate:

```bash
python generate_data.py --num-transactions 50000 --fraud-rate 0.005
```

### Generate Sample Dataset

Generate a small sample for testing:

```bash
python generate_data.py --num-transactions 1000 --output-dir ./samples
```

## Configuration

### Configuration File

The `config.yaml` file controls all aspects of data generation:

```yaml
# General Settings
general:
  random_seed: 42
  output_dir: "./data"
  output_formats: ["csv", "parquet"]

# Dataset Size
dataset:
  num_transactions: 100000
  fraud_rate: 0.003  # 0.3%
  date_range:
    start_date: "2023-01-01"
    end_date: "2024-12-31"

# Customer Demographics
customers:
  num_customers: 10000
  age_distribution:
    "18-25": 0.15
    "26-35": 0.25
    "36-45": 0.25
    "46-55": 0.20
    "56-65": 0.10
    "65+": 0.05

# ... more configuration options
```

### Command-Line Arguments

Override configuration with command-line arguments:

```bash
python generate_data.py \
  --config custom_config.yaml \
  --num-transactions 50000 \
  --fraud-rate 0.005 \
  --output-dir ./output \
  --seed 12345
```

### Available Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--config` | String | Path to configuration file |
| `--num-transactions` | Integer | Number of transactions to generate |
| `--fraud-rate` | Float | Fraud rate (e.g., 0.003 for 0.3%) |
| `--output-dir` | String | Output directory path |
| `--seed` | Integer | Random seed for reproducibility |
| `--no-save` | Flag | Generate but don't save |
| `--summary-only` | Flag | Only print statistics |

## Usage Examples

### Basic Usage

```python
# Load the generated data
import pandas as pd

df = pd.read_csv('data/transactions_YYYYMMDD_HHMMSS.csv')

# Check fraud distribution
print(df['is_fraud'].value_counts())
print(f"Fraud rate: {df['is_fraud'].mean():.4f}")

# Analyze by scenario
fraud_txns = df[df['is_fraud'] == 1]
print(fraud_txns['merchant_category'].value_counts())
```

### Train a Fraud Detection Model

```python
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score

# Load data
df = pd.read_csv('data/transactions_YYYYMMDD_HHMMSS.csv')

# Select features
feature_cols = [
    'amount', 'amount_log', 'hour', 'day_of_week',
    'is_weekend', 'is_night', 'account_age_months',
    'customer_avg_amount', 'amount_deviation',
    'txn_count_24h', 'is_foreign_state', 'merchant_risk_score'
]

X = df[feature_cols]
y = df['is_fraud']

# Split data (time-based)
split_idx = int(len(df) * 0.8)
X_train, X_test = X[:split_idx], X[split_idx:]
y_train, y_test = y[:split_idx], y[split_idx:]

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
y_proba = model.predict_proba(X_test)[:, 1]

print(classification_report(y_test, y_pred))
print(f"ROC-AUC: {roc_auc_score(y_test, y_proba):.4f}")
```

### Exploratory Data Analysis

See the included Jupyter notebook for comprehensive EDA:

```bash
jupyter notebook notebooks/eda_analysis.ipynb
```

## Project Structure

```
creditcard-fraud-syntheticdata-generation/
├── src/
│   ├── __init__.py
│   ├── transaction_generator.py    # Main generator class
│   └── fraud_scenarios.py          # Fraud pattern implementations
├── data/                            # Generated datasets (gitignored)
│   └── samples/                     # Sample datasets
├── notebooks/
│   └── eda_analysis.ipynb          # Exploratory data analysis
├── docs/
│   └── DATA_DICTIONARY.md          # Complete feature documentation
├── config.yaml                      # Configuration file
├── generate_data.py                # CLI entry point
├── requirements.txt                # Python dependencies
└── README.md                        # This file
```

## Data Schema

### Primary Features

| Feature | Type | Description |
|---------|------|-------------|
| transaction_id | String | Unique transaction identifier |
| customer_id | String | Anonymized customer ID |
| timestamp | Datetime | Transaction timestamp |
| amount | Float | Transaction amount (USD) |
| merchant_id | String | Merchant identifier |
| merchant_category | String | Merchant category |
| transaction_type | String | online/in_person |
| transaction_state | String | US state code |
| transaction_country | String | Country code |
| device_fingerprint | String | Anonymized device hash |
| ip_address | String | Synthetic IP address |
| card_type | String | Card brand |
| response_code | String | APPROVED/DECLINED |

### Customer Features

| Feature | Type | Description |
|---------|------|-------------|
| age_group | String | Customer age range |
| account_age_months | Integer | Account age in months |

### Derived Features

| Feature | Type | Description |
|---------|------|-------------|
| hour | Integer | Transaction hour (0-23) |
| day_of_week | Integer | Day of week (0-6) |
| is_weekend | Integer | Weekend flag |
| is_night | Integer | Night hours flag |
| amount_log | Float | Log-transformed amount |
| customer_avg_amount | Float | Customer average amount |
| amount_deviation | Float | Z-score from customer avg |
| txn_count_24h | Integer | Transactions in last 24h |
| is_foreign_state | Integer | Outside home state flag |
| merchant_risk_score | Integer | High-risk category flag |

### Target Variable

| Feature | Type | Description |
|---------|------|-------------|
| is_fraud | Integer | 0=legitimate, 1=fraud |

For complete feature documentation, see [DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

## Output Files

### Transaction Dataset
- **CSV:** `data/transactions_YYYYMMDD_HHMMSS.csv`
- **Parquet:** `data/transactions_YYYYMMDD_HHMMSS.parquet`
- **JSON:** `data/transactions_YYYYMMDD_HHMMSS.json` (optional)

### Metadata
- **File:** `data/metadata_YYYYMMDD_HHMMSS.json`
- **Contents:**
  - Generation timestamp
  - Configuration parameters
  - Random seed
  - Dataset statistics

### Sample Dataset
- **File:** `data/samples/sample_1000.csv`
- **Contents:** First 1000 rows of generated data

## Privacy & Compliance

### Completely Synthetic Data

- **No real customer data** - All customer IDs, card numbers, names, addresses are synthetically generated
- **Anonymized identifiers** - All IDs are hashed and not reversible
- **Synthetic IP addresses** - Generated IPs do not correspond to real addresses
- **Fake device fingerprints** - Random hashes with no real device information

### Compliance

This synthetic data generator:
- ✅ GDPR compliant (no personal data)
- ✅ PCI-DSS compliant (no real card data)
- ✅ CCPA compliant (no consumer data)
- ✅ Safe for development, testing, and training

### Use Cases

- ✅ Machine learning model training
- ✅ Algorithm development and testing
- ✅ Educational purposes
- ✅ Proof-of-concept demonstrations
- ✅ Benchmarking fraud detection systems
- ❌ Should not be used for production fraud detection without real data validation

## Performance

### Generation Speed

- **~10,000 transactions/second** on modern hardware
- **100,000 transactions** in ~10 seconds
- **1,000,000 transactions** in ~2 minutes

### Memory Usage

- **~100 MB** for 100,000 transactions
- **~1 GB** for 1,000,000 transactions

## Troubleshooting

### Common Issues

1. **Import Error: No module named 'faker'**
   ```bash
   pip install -r requirements.txt
   ```

2. **Memory Error with large datasets**
   - Reduce `num_transactions` in config
   - Generate data in batches
   - Use Parquet format (more memory efficient)

3. **Slow generation**
   - Reduce `num_customers` for faster generation
   - Disable derived features in config
   - Use faster output format (Parquet vs CSV)

## Advanced Usage

### Custom Fraud Scenarios

Extend the `FraudScenarios` class to add new fraud patterns:

```python
# src/fraud_scenarios.py

def _generate_custom_fraud(self, count: int) -> List[Dict]:
    """Your custom fraud pattern"""
    transactions = []
    # Implementation here
    return transactions
```

### Custom Configuration

Create a custom configuration file:

```bash
cp config.yaml my_config.yaml
# Edit my_config.yaml
python generate_data.py --config my_config.yaml
```

### Batch Generation

Generate multiple datasets with different parameters:

```bash
for rate in 0.001 0.003 0.005; do
  python generate_data.py \
    --fraud-rate $rate \
    --output-dir data/fraud_rate_${rate}
done
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is provided as-is for educational and research purposes.

## Citation

If you use this data generator in your research or project, please cite:

```bibtex
@software{synthetic_fraud_generator,
  title={Synthetic Credit Card Fraud Detection Data Generator},
  author={Your Name},
  year={2025},
  url={https://github.com/yourusername/creditcard-fraud-syntheticdata-generation}
}
```

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check the [DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md) for feature documentation
- Review the [EDA notebook](notebooks/eda_analysis.ipynb) for usage examples

## Acknowledgments

- Inspired by real-world fraud detection challenges in retail banking
- Built with pandas, numpy, and Faker libraries
- Designed for privacy-first synthetic data generation

---

**Version:** 1.0.0
**Last Updated:** 2025-11-13
**Status:** Production Ready

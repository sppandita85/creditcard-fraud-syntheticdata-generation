"""
Main Transaction Generator Module

This module contains the core logic for generating synthetic credit card transactions
with realistic fraud patterns for model training.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from faker import Faker
import hashlib
import random
from typing import Dict, List, Tuple
import warnings

warnings.filterwarnings('ignore')


class TransactionGenerator:
    """
    Generates synthetic credit card transaction data with fraud patterns.
    """

    def __init__(self, config: Dict):
        """
        Initialize the transaction generator.

        Args:
            config: Configuration dictionary with generation parameters
        """
        self.config = config
        self.random_seed = config['general']['random_seed']

        # Set random seeds for reproducibility
        np.random.seed(self.random_seed)
        random.seed(self.random_seed)
        self.fake = Faker()
        Faker.seed(self.random_seed)

        # Initialize parameters
        self.num_transactions = config['dataset']['num_transactions']
        self.fraud_rate = config['dataset']['fraud_rate']
        self.num_customers = config['customers']['num_customers']

        # Parse date range
        self.start_date = datetime.strptime(config['dataset']['date_range']['start_date'], '%Y-%m-%d')
        self.end_date = datetime.strptime(config['dataset']['date_range']['end_date'], '%Y-%m-%d')

        # Initialize customer data
        self.customers = self._generate_customers()

        # Statistics tracking
        self.generation_metadata = {
            'generation_timestamp': datetime.now().isoformat(),
            'num_transactions': self.num_transactions,
            'fraud_rate': self.fraud_rate,
            'random_seed': self.random_seed
        }

    def _generate_customers(self) -> pd.DataFrame:
        """
        Generate synthetic customer profiles.

        Returns:
            DataFrame with customer information
        """
        customers = []

        age_groups = list(self.config['customers']['age_distribution'].keys())
        age_weights = list(self.config['customers']['age_distribution'].values())

        for i in range(self.num_customers):
            customer_id = f"CUST_{i:08d}"
            age_group = np.random.choice(age_groups, p=age_weights)

            # Generate account age
            account_age_months = np.random.randint(
                self.config['customers']['account_age_months']['min'],
                self.config['customers']['account_age_months']['max']
            )

            # Generate typical spending pattern
            typical_amount_mean = np.random.lognormal(mean=4.0, sigma=0.8)
            typical_amount_std = typical_amount_mean * 0.5

            # Preferred merchant categories (each customer has preferences)
            preferred_categories = np.random.choice(
                self.config['transactions']['merchant_categories'],
                size=np.random.randint(3, 7),
                replace=False
            ).tolist()

            # Home location
            home_state = np.random.choice(self.config['geography']['us_states'])
            home_country = 'US'

            # Card type
            card_type = np.random.choice(self.config['transactions']['card_types'])

            # Generate card number hash (anonymized)
            card_hash = hashlib.sha256(f"{customer_id}_{i}".encode()).hexdigest()[:16]

            customers.append({
                'customer_id': customer_id,
                'age_group': age_group,
                'account_age_months': account_age_months,
                'typical_amount_mean': typical_amount_mean,
                'typical_amount_std': typical_amount_std,
                'preferred_categories': preferred_categories,
                'home_state': home_state,
                'home_country': home_country,
                'card_type': card_type,
                'card_hash': card_hash
            })

        return pd.DataFrame(customers)

    def _generate_timestamp(self) -> datetime:
        """Generate a random timestamp within the date range."""
        time_delta = self.end_date - self.start_date
        random_seconds = np.random.randint(0, int(time_delta.total_seconds()))
        timestamp = self.start_date + timedelta(seconds=random_seconds)

        # Add some clustering around business hours for legitimate transactions
        if np.random.random() < 0.7:  # 70% during business hours
            hour = np.random.choice(range(8, 22), p=[0.05, 0.08, 0.1, 0.12, 0.15,
                                                       0.15, 0.12, 0.1, 0.08, 0.03,
                                                       0.01, 0.005, 0.005, 0.0])
            timestamp = timestamp.replace(hour=hour)

        return timestamp

    def _generate_device_fingerprint(self) -> str:
        """Generate a device fingerprint hash."""
        return hashlib.md5(f"{np.random.randint(0, 100000)}".encode()).hexdigest()[:16]

    def _generate_ip_address(self, country: str = 'US') -> str:
        """Generate a synthetic IP address."""
        # Simplified IP generation based on country
        ip_ranges = {
            'US': (3, 255),
            'CA': (24, 70),
            'GB': (81, 95),
            'DE': (46, 62),
            'FR': (80, 90),
            'AU': (1, 27),
            'JP': (27, 61)
        }

        range_start, range_end = ip_ranges.get(country, (1, 255))
        return f"{np.random.randint(range_start, range_end)}.{np.random.randint(0, 255)}." \
               f"{np.random.randint(0, 255)}.{np.random.randint(0, 255)}"

    def _generate_merchant_id(self, category: str) -> str:
        """Generate a merchant ID for a given category."""
        category_code = category[:3].upper()
        merchant_num = np.random.randint(10000, 99999)
        return f"MER_{category_code}_{merchant_num}"

    def generate_transactions(self) -> pd.DataFrame:
        """
        Generate the complete transaction dataset.

        Returns:
            DataFrame with all transactions
        """
        print(f"Generating {self.num_transactions} transactions...")

        transactions = []
        num_fraud = int(self.num_transactions * self.fraud_rate)
        num_legitimate = self.num_transactions - num_fraud

        print(f"  - Legitimate transactions: {num_legitimate}")
        print(f"  - Fraudulent transactions: {num_fraud}")

        # Generate legitimate transactions
        print("\nGenerating legitimate transactions...")
        legitimate_txns = self._generate_legitimate_transactions(num_legitimate)
        transactions.extend(legitimate_txns)

        # Generate fraudulent transactions
        print("Generating fraudulent transactions...")
        fraud_txns = self._generate_fraudulent_transactions(num_fraud)
        transactions.extend(fraud_txns)

        # Convert to DataFrame
        df = pd.DataFrame(transactions)

        # Shuffle the transactions
        df = df.sample(frac=1, random_state=self.random_seed).reset_index(drop=True)

        # Add transaction IDs
        df['transaction_id'] = [f"TXN_{i:010d}" for i in range(len(df))]

        # Sort by timestamp
        df = df.sort_values('timestamp').reset_index(drop=True)

        # Add derived features
        print("\nAdding derived features...")
        df = self._add_derived_features(df)

        # Add some noise and missing values
        df = self._add_data_quality_issues(df)

        print(f"\nDataset generation complete!")
        print(f"Total transactions: {len(df)}")
        print(f"Fraud rate: {df['is_fraud'].mean():.4f}")

        return df

    def _generate_legitimate_transactions(self, num_transactions: int) -> List[Dict]:
        """Generate legitimate transactions."""
        transactions = []

        for _ in range(num_transactions):
            # Select random customer
            customer = self.customers.sample(1).iloc[0]

            # Generate transaction details
            timestamp = self._generate_timestamp()

            # Amount based on customer's typical spending
            amount = max(1.0, np.random.normal(
                customer['typical_amount_mean'],
                customer['typical_amount_std']
            ))

            # Merchant category (prefer customer's preferences)
            if np.random.random() < 0.7:  # 70% chance of preferred category
                merchant_category = np.random.choice(customer['preferred_categories'])
            else:
                merchant_category = np.random.choice(
                    self.config['transactions']['merchant_categories']
                )

            # Transaction type
            is_online = np.random.random() < self.config['transactions']['transaction_types']['online']

            # Location (usually home location)
            if np.random.random() < 0.85:  # 85% in home location
                transaction_state = customer['home_state']
                transaction_country = customer['home_country']
            else:  # Occasional travel
                transaction_state = np.random.choice(self.config['geography']['us_states'])
                transaction_country = 'US'

            # Device and IP
            device_fingerprint = self._generate_device_fingerprint()
            ip_address = self._generate_ip_address(transaction_country)

            # Merchant
            merchant_id = self._generate_merchant_id(merchant_category)

            # Response code (legitimate transactions usually approved)
            response_code = 'APPROVED' if np.random.random() < 0.95 else 'DECLINED'

            transactions.append({
                'customer_id': customer['customer_id'],
                'card_hash': customer['card_hash'],
                'card_type': customer['card_type'],
                'timestamp': timestamp,
                'amount': round(amount, 2),
                'merchant_id': merchant_id,
                'merchant_category': merchant_category,
                'transaction_type': 'online' if is_online else 'in_person',
                'transaction_state': transaction_state,
                'transaction_country': transaction_country,
                'device_fingerprint': device_fingerprint,
                'ip_address': ip_address,
                'response_code': response_code,
                'age_group': customer['age_group'],
                'account_age_months': customer['account_age_months'],
                'is_fraud': 0
            })

        return transactions

    def _generate_fraudulent_transactions(self, num_transactions: int) -> List[Dict]:
        """Generate fraudulent transactions using various fraud scenarios."""
        try:
            from .fraud_scenarios import FraudScenarios
        except ImportError:
            from fraud_scenarios import FraudScenarios

        fraud_gen = FraudScenarios(self.config, self.customers, self)
        return fraud_gen.generate_fraud_transactions(num_transactions)

    def _add_derived_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add derived features for model training.

        Args:
            df: Transaction DataFrame

        Returns:
            DataFrame with additional features
        """
        # Sort by customer and timestamp
        df = df.sort_values(['customer_id', 'timestamp']).reset_index(drop=True)

        # Time-based features
        df['hour'] = pd.to_datetime(df['timestamp']).dt.hour
        df['day_of_week'] = pd.to_datetime(df['timestamp']).dt.dayofweek
        df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
        df['is_night'] = df['hour'].isin([22, 23, 0, 1, 2, 3, 4, 5]).astype(int)

        # Amount features
        df['amount_log'] = np.log1p(df['amount'])

        # Customer-level aggregations
        customer_stats = df.groupby('customer_id').agg({
            'amount': ['mean', 'std', 'count'],
            'merchant_category': 'nunique'
        }).reset_index()

        customer_stats.columns = ['customer_id', 'customer_avg_amount',
                                 'customer_std_amount', 'customer_txn_count',
                                 'customer_unique_merchants']

        df = df.merge(customer_stats, on='customer_id', how='left')

        # Amount deviation from customer average
        df['amount_deviation'] = (df['amount'] - df['customer_avg_amount']) / (df['customer_std_amount'] + 1)

        # Velocity features (transactions in last 24 hours)
        # Convert timestamp to datetime if not already
        df['timestamp'] = pd.to_datetime(df['timestamp'])

        # Calculate 24h transaction count using a simple approach
        df['txn_count_24h'] = 0
        for customer_id in df['customer_id'].unique():
            cust_mask = df['customer_id'] == customer_id
            cust_df = df[cust_mask].sort_values('timestamp')

            for idx in cust_df.index:
                current_time = df.loc[idx, 'timestamp']
                time_24h_ago = current_time - pd.Timedelta(hours=24)

                # Count transactions in last 24 hours for this customer
                count = ((df.loc[cust_mask, 'timestamp'] < current_time) &
                        (df.loc[cust_mask, 'timestamp'] >= time_24h_ago)).sum()
                df.loc[idx, 'txn_count_24h'] = count + 1  # Include current transaction

        # Distance from home state
        df['is_foreign_state'] = (df['transaction_state'] != df.groupby('customer_id')['transaction_state'].transform('first')).astype(int)

        # Merchant risk score (simplified)
        high_risk_categories = ['Electronics', 'Jewelry', 'Online Retail']
        df['merchant_risk_score'] = df['merchant_category'].isin(high_risk_categories).astype(int)

        return df

    def _add_data_quality_issues(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add realistic data quality issues (missing values, noise).

        Args:
            df: Transaction DataFrame

        Returns:
            DataFrame with data quality issues
        """
        missing_rate = self.config['data_quality']['missing_data_rate']
        noise_level = self.config['data_quality']['noise_level']

        # Add missing values to some fields (not critical ones)
        optional_fields = ['device_fingerprint', 'ip_address']
        for field in optional_fields:
            if field in df.columns:
                mask = np.random.random(len(df)) < missing_rate
                df.loc[mask, field] = None

        # Add small noise to amount (rounding errors, etc.)
        noise_mask = np.random.random(len(df)) < noise_level
        noise = np.random.normal(0, 0.5, size=noise_mask.sum())
        df.loc[noise_mask, 'amount'] = df.loc[noise_mask, 'amount'] + noise
        df['amount'] = df['amount'].clip(lower=0.01).round(2)

        return df

    def save_dataset(self, df: pd.DataFrame, output_dir: str = None):
        """
        Save the dataset to disk in configured formats.

        Args:
            df: Transaction DataFrame
            output_dir: Output directory path
        """
        if output_dir is None:
            output_dir = self.config['general']['output_dir']

        import os
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        for fmt in self.config['general']['output_formats']:
            if fmt == 'csv':
                filepath = f"{output_dir}/transactions_{timestamp}.csv"
                df.to_csv(filepath, index=False)
                print(f"\nSaved CSV to: {filepath}")

            elif fmt == 'parquet':
                filepath = f"{output_dir}/transactions_{timestamp}.parquet"
                df.to_parquet(filepath, index=False, engine='pyarrow')
                print(f"Saved Parquet to: {filepath}")

            elif fmt == 'json':
                filepath = f"{output_dir}/transactions_{timestamp}.json"
                df.to_json(filepath, orient='records', lines=True)
                print(f"Saved JSON to: {filepath}")

        # Save metadata
        metadata_path = f"{output_dir}/metadata_{timestamp}.json"
        import json
        with open(metadata_path, 'w') as f:
            json.dump(self.generation_metadata, f, indent=2)
        print(f"Saved metadata to: {metadata_path}")

    def get_summary_statistics(self, df: pd.DataFrame) -> Dict:
        """
        Generate summary statistics for the dataset.

        Args:
            df: Transaction DataFrame

        Returns:
            Dictionary with summary statistics
        """
        stats = {
            'total_transactions': len(df),
            'fraud_count': df['is_fraud'].sum(),
            'fraud_rate': df['is_fraud'].mean(),
            'date_range': {
                'start': df['timestamp'].min(),
                'end': df['timestamp'].max()
            },
            'amount_stats': {
                'mean': df['amount'].mean(),
                'median': df['amount'].median(),
                'std': df['amount'].std(),
                'min': df['amount'].min(),
                'max': df['amount'].max()
            },
            'unique_customers': df['customer_id'].nunique(),
            'unique_merchants': df['merchant_id'].nunique(),
            'transaction_types': df['transaction_type'].value_counts().to_dict(),
            'top_merchant_categories': df['merchant_category'].value_counts().head(5).to_dict(),
            'response_codes': df['response_code'].value_counts().to_dict()
        }

        return stats

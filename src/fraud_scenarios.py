"""
Fraud Scenario Generator Module

This module implements various fraud patterns for synthetic transaction generation.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List
import random


class FraudScenarios:
    """
    Implements various credit card fraud scenarios.
    """

    def __init__(self, config: Dict, customers: pd.DataFrame, generator):
        """
        Initialize fraud scenario generator.

        Args:
            config: Configuration dictionary
            customers: DataFrame with customer profiles
            generator: Reference to main TransactionGenerator
        """
        self.config = config
        self.customers = customers
        self.generator = generator

        # Fraud scenario weights
        self.scenario_weights = config['fraud_scenarios']

    def generate_fraud_transactions(self, num_fraud: int) -> List[Dict]:
        """
        Generate fraudulent transactions based on scenario weights.

        Args:
            num_fraud: Number of fraudulent transactions to generate

        Returns:
            List of fraudulent transaction dictionaries
        """
        fraud_transactions = []

        # Distribute fraud transactions across scenarios
        scenarios = list(self.scenario_weights.keys())
        weights = list(self.scenario_weights.values())

        scenario_counts = {}
        for scenario in scenarios:
            count = int(num_fraud * self.scenario_weights[scenario])
            scenario_counts[scenario] = count

        # Adjust for rounding errors
        total_assigned = sum(scenario_counts.values())
        if total_assigned < num_fraud:
            scenario_counts[scenarios[0]] += (num_fraud - total_assigned)

        # Generate transactions for each scenario
        for scenario, count in scenario_counts.items():
            if count > 0:
                print(f"  - {scenario}: {count} transactions")
                method = getattr(self, f'_generate_{scenario}')
                fraud_transactions.extend(method(count))

        return fraud_transactions

    def _generate_card_not_present(self, count: int) -> List[Dict]:
        """
        Generate card-not-present fraud (online transactions).

        Characteristics:
        - Online transactions only
        - Often high amounts
        - Foreign locations
        - Multiple transactions in short time
        - Different merchants
        """
        transactions = []

        for _ in range(count):
            # Select victim customer
            customer = self.customers.sample(1).iloc[0]

            # Fraud timestamp
            timestamp = self.generator._generate_timestamp()

            # Higher amount for CNP fraud
            amount = np.random.uniform(
                self.config['transactions']['amount']['fraud']['min'],
                self.config['transactions']['amount']['fraud']['max']
            )

            # Random merchant category (often electronics, jewelry)
            high_value_categories = ['Electronics', 'Jewelry', 'Online Retail']
            merchant_category = np.random.choice(
                high_value_categories + self.config['transactions']['merchant_categories']
            )

            # Foreign location (fraudster location)
            foreign_countries = [c for c in self.config['geography']['countries']
                               if c != customer['home_country']]
            transaction_country = np.random.choice(foreign_countries)

            if transaction_country == 'US':
                transaction_state = np.random.choice(self.config['geography']['us_states'])
            else:
                transaction_state = 'N/A'

            # Different device and IP
            device_fingerprint = self.generator._generate_device_fingerprint()
            ip_address = self.generator._generate_ip_address(transaction_country)

            merchant_id = self.generator._generate_merchant_id(merchant_category)

            transactions.append({
                'customer_id': customer['customer_id'],
                'card_hash': customer['card_hash'],
                'card_type': customer['card_type'],
                'timestamp': timestamp,
                'amount': round(amount, 2),
                'merchant_id': merchant_id,
                'merchant_category': merchant_category,
                'transaction_type': 'online',
                'transaction_state': transaction_state,
                'transaction_country': transaction_country,
                'device_fingerprint': device_fingerprint,
                'ip_address': ip_address,
                'response_code': 'APPROVED',
                'age_group': customer['age_group'],
                'account_age_months': customer['account_age_months'],
                'is_fraud': 1
            })

        return transactions

    def _generate_card_cloning(self, count: int) -> List[Dict]:
        """
        Generate card cloning/skimming fraud.

        Characteristics:
        - In-person transactions
        - ATM withdrawals or gas stations
        - Same general area as victim
        - Multiple small transactions
        """
        transactions = []

        for _ in range(count):
            customer = self.customers.sample(1).iloc[0]

            # Fraud timestamp
            timestamp = self.generator._generate_timestamp()

            # Smaller amounts for cloned card
            amount = np.random.uniform(20, 500)

            # Common cloning targets
            cloning_categories = ['Gas Station', 'ATM', 'Grocery', 'Restaurant']
            merchant_category = np.random.choice(cloning_categories)

            # Usually same or nearby location
            if np.random.random() < 0.7:
                transaction_state = customer['home_state']
            else:
                # Nearby state
                transaction_state = np.random.choice(self.config['geography']['us_states'])

            transaction_country = 'US'

            # Different device (cloned card)
            device_fingerprint = self.generator._generate_device_fingerprint()
            ip_address = self.generator._generate_ip_address(transaction_country)

            merchant_id = self.generator._generate_merchant_id(merchant_category)

            transactions.append({
                'customer_id': customer['customer_id'],
                'card_hash': customer['card_hash'],
                'card_type': customer['card_type'],
                'timestamp': timestamp,
                'amount': round(amount, 2),
                'merchant_id': merchant_id,
                'merchant_category': merchant_category,
                'transaction_type': 'in_person',
                'transaction_state': transaction_state,
                'transaction_country': transaction_country,
                'device_fingerprint': device_fingerprint,
                'ip_address': ip_address,
                'response_code': 'APPROVED',
                'age_group': customer['age_group'],
                'account_age_months': customer['account_age_months'],
                'is_fraud': 1
            })

        return transactions

    def _generate_account_takeover(self, count: int) -> List[Dict]:
        """
        Generate account takeover fraud.

        Characteristics:
        - Multiple rapid transactions
        - Mix of online and in-person
        - New device fingerprint
        - Address/profile changes
        - High amounts
        """
        transactions = []
        num_takeovers = count // 5  # Each takeover generates ~5 transactions

        for _ in range(num_takeovers):
            customer = self.customers.sample(1).iloc[0]

            # Takeover timestamp
            base_timestamp = self.generator._generate_timestamp()

            # New device (fraudster's device)
            fraud_device = self.generator._generate_device_fingerprint()
            fraud_ip = self.generator._generate_ip_address('US')

            # Generate burst of transactions
            num_txns = np.random.randint(3, 8)

            for i in range(min(num_txns, count - len(transactions))):
                # Transactions within a few hours
                timestamp = base_timestamp + timedelta(minutes=np.random.randint(5, 180))

                # Escalating amounts
                amount = np.random.uniform(100, 2000) * (1 + i * 0.3)

                merchant_category = np.random.choice(
                    self.config['transactions']['merchant_categories']
                )

                # Random location
                transaction_state = np.random.choice(self.config['geography']['us_states'])
                transaction_country = 'US'

                transaction_type = np.random.choice(['online', 'in_person'])
                merchant_id = self.generator._generate_merchant_id(merchant_category)

                transactions.append({
                    'customer_id': customer['customer_id'],
                    'card_hash': customer['card_hash'],
                    'card_type': customer['card_type'],
                    'timestamp': timestamp,
                    'amount': round(amount, 2),
                    'merchant_id': merchant_id,
                    'merchant_category': merchant_category,
                    'transaction_type': transaction_type,
                    'transaction_state': transaction_state,
                    'transaction_country': transaction_country,
                    'device_fingerprint': fraud_device,
                    'ip_address': fraud_ip,
                    'response_code': 'APPROVED',
                    'age_group': customer['age_group'],
                    'account_age_months': customer['account_age_months'],
                    'is_fraud': 1
                })

        return transactions[:count]

    def _generate_friendly_fraud(self, count: int) -> List[Dict]:
        """
        Generate friendly fraud (chargeback abuse).

        Characteristics:
        - Legitimate-looking transactions
        - Customer's own device/location
        - Usually online purchases
        - Reasonable amounts
        - Customer later disputes
        """
        transactions = []

        for _ in range(count):
            customer = self.customers.sample(1).iloc[0]

            timestamp = self.generator._generate_timestamp()

            # Normal amount range
            amount = max(50, np.random.normal(
                customer['typical_amount_mean'] * 1.5,
                customer['typical_amount_std']
            ))

            # Usually online retail or subscription
            merchant_category = np.random.choice([
                'Online Retail', 'Subscription Services', 'Electronics',
                'Clothing', 'Entertainment'
            ])

            # Customer's location
            transaction_state = customer['home_state']
            transaction_country = customer['home_country']

            # Customer's device
            device_fingerprint = self.generator._generate_device_fingerprint()
            ip_address = self.generator._generate_ip_address(transaction_country)

            merchant_id = self.generator._generate_merchant_id(merchant_category)

            transactions.append({
                'customer_id': customer['customer_id'],
                'card_hash': customer['card_hash'],
                'card_type': customer['card_type'],
                'timestamp': timestamp,
                'amount': round(amount, 2),
                'merchant_id': merchant_id,
                'merchant_category': merchant_category,
                'transaction_type': 'online',
                'transaction_state': transaction_state,
                'transaction_country': transaction_country,
                'device_fingerprint': device_fingerprint,
                'ip_address': ip_address,
                'response_code': 'APPROVED',
                'age_group': customer['age_group'],
                'account_age_months': customer['account_age_months'],
                'is_fraud': 1
            })

        return transactions

    def _generate_amount_manipulation(self, count: int) -> List[Dict]:
        """
        Generate amount manipulation fraud.

        Characteristics:
        - Unusual amount patterns (e.g., $999.99, $1999.99)
        - Just below authorization limits
        - Round numbers or specific patterns
        """
        transactions = []

        for _ in range(count):
            customer = self.customers.sample(1).iloc[0]

            timestamp = self.generator._generate_timestamp()

            # Suspicious amounts (just below limits)
            suspicious_amounts = [99.99, 199.99, 499.99, 999.99, 1999.99, 2999.99]
            amount = np.random.choice(suspicious_amounts)

            merchant_category = np.random.choice(
                self.config['transactions']['merchant_categories']
            )

            # Can be either location
            if np.random.random() < 0.5:
                transaction_state = customer['home_state']
                transaction_country = customer['home_country']
            else:
                transaction_state = np.random.choice(self.config['geography']['us_states'])
                transaction_country = 'US'

            transaction_type = np.random.choice(['online', 'in_person'])
            device_fingerprint = self.generator._generate_device_fingerprint()
            ip_address = self.generator._generate_ip_address(transaction_country)

            merchant_id = self.generator._generate_merchant_id(merchant_category)

            transactions.append({
                'customer_id': customer['customer_id'],
                'card_hash': customer['card_hash'],
                'card_type': customer['card_type'],
                'timestamp': timestamp,
                'amount': amount,
                'merchant_id': merchant_id,
                'merchant_category': merchant_category,
                'transaction_type': transaction_type,
                'transaction_state': transaction_state,
                'transaction_country': transaction_country,
                'device_fingerprint': device_fingerprint,
                'ip_address': ip_address,
                'response_code': 'APPROVED',
                'age_group': customer['age_group'],
                'account_age_months': customer['account_age_months'],
                'is_fraud': 1
            })

        return transactions

    def _generate_geographic_anomaly(self, count: int) -> List[Dict]:
        """
        Generate geographic anomaly fraud (velocity).

        Characteristics:
        - Impossible travel patterns
        - Multiple locations in short time
        - Distant locations from home
        """
        transactions = []
        num_patterns = count // 3  # Each pattern generates 3 transactions

        for _ in range(num_patterns):
            customer = self.customers.sample(1).iloc[0]

            # Base timestamp
            base_timestamp = self.generator._generate_timestamp()

            # Generate transactions in multiple distant locations
            locations = random.sample(self.config['geography']['us_states'], 3)

            for i, location in enumerate(locations[:min(3, count - len(transactions))]):
                # Very short time between distant transactions
                timestamp = base_timestamp + timedelta(minutes=np.random.randint(10, 60))

                amount = np.random.uniform(50, 800)

                merchant_category = np.random.choice(
                    self.config['transactions']['merchant_categories']
                )

                transaction_state = location
                transaction_country = 'US'

                transaction_type = np.random.choice(['online', 'in_person'])
                device_fingerprint = self.generator._generate_device_fingerprint()
                ip_address = self.generator._generate_ip_address(transaction_country)

                merchant_id = self.generator._generate_merchant_id(merchant_category)

                transactions.append({
                    'customer_id': customer['customer_id'],
                    'card_hash': customer['card_hash'],
                    'card_type': customer['card_type'],
                    'timestamp': timestamp,
                    'amount': round(amount, 2),
                    'merchant_id': merchant_id,
                    'merchant_category': merchant_category,
                    'transaction_type': transaction_type,
                    'transaction_state': transaction_state,
                    'transaction_country': transaction_country,
                    'device_fingerprint': device_fingerprint,
                    'ip_address': ip_address,
                    'response_code': 'APPROVED',
                    'age_group': customer['age_group'],
                    'account_age_months': customer['account_age_months'],
                    'is_fraud': 1
                })

        return transactions[:count]

    def _generate_time_anomaly(self, count: int) -> List[Dict]:
        """
        Generate time-based anomaly fraud.

        Characteristics:
        - Transactions at unusual hours (2-6 AM)
        - Different from customer's normal pattern
        - Often higher amounts
        """
        transactions = []

        for _ in range(count):
            customer = self.customers.sample(1).iloc[0]

            # Generate timestamp with unusual hour
            timestamp = self.generator._generate_timestamp()
            unusual_hour = np.random.randint(0, 6)  # Midnight to 6 AM
            timestamp = timestamp.replace(hour=unusual_hour)

            amount = np.random.uniform(200, 1500)

            merchant_category = np.random.choice(
                self.config['transactions']['merchant_categories']
            )

            # Often online
            transaction_type = 'online' if np.random.random() < 0.7 else 'in_person'

            transaction_state = np.random.choice(self.config['geography']['us_states'])
            transaction_country = 'US'

            device_fingerprint = self.generator._generate_device_fingerprint()
            ip_address = self.generator._generate_ip_address(transaction_country)

            merchant_id = self.generator._generate_merchant_id(merchant_category)

            transactions.append({
                'customer_id': customer['customer_id'],
                'card_hash': customer['card_hash'],
                'card_type': customer['card_type'],
                'timestamp': timestamp,
                'amount': round(amount, 2),
                'merchant_id': merchant_id,
                'merchant_category': merchant_category,
                'transaction_type': transaction_type,
                'transaction_state': transaction_state,
                'transaction_country': transaction_country,
                'device_fingerprint': device_fingerprint,
                'ip_address': ip_address,
                'response_code': 'APPROVED',
                'age_group': customer['age_group'],
                'account_age_months': customer['account_age_months'],
                'is_fraud': 1
            })

        return transactions

    def _generate_merchant_mismatch(self, count: int) -> List[Dict]:
        """
        Generate merchant category mismatch fraud.

        Characteristics:
        - Unusual merchant for customer
        - Category never used before
        - Often high-risk categories
        """
        transactions = []

        for _ in range(count):
            customer = self.customers.sample(1).iloc[0]

            timestamp = self.generator._generate_timestamp()

            # Select category customer never uses
            all_categories = set(self.config['transactions']['merchant_categories'])
            preferred = set(customer['preferred_categories'])
            unusual_categories = list(all_categories - preferred)

            if unusual_categories:
                merchant_category = np.random.choice(unusual_categories)
            else:
                merchant_category = 'Jewelry'

            amount = np.random.uniform(300, 2000)

            transaction_type = np.random.choice(['online', 'in_person'])
            transaction_state = np.random.choice(self.config['geography']['us_states'])
            transaction_country = 'US'

            device_fingerprint = self.generator._generate_device_fingerprint()
            ip_address = self.generator._generate_ip_address(transaction_country)

            merchant_id = self.generator._generate_merchant_id(merchant_category)

            transactions.append({
                'customer_id': customer['customer_id'],
                'card_hash': customer['card_hash'],
                'card_type': customer['card_type'],
                'timestamp': timestamp,
                'amount': round(amount, 2),
                'merchant_id': merchant_id,
                'merchant_category': merchant_category,
                'transaction_type': transaction_type,
                'transaction_state': transaction_state,
                'transaction_country': transaction_country,
                'device_fingerprint': device_fingerprint,
                'ip_address': ip_address,
                'response_code': 'APPROVED',
                'age_group': customer['age_group'],
                'account_age_months': customer['account_age_months'],
                'is_fraud': 1
            })

        return transactions

    def _generate_multiple_declines(self, count: int) -> List[Dict]:
        """
        Generate multiple decline attempts followed by approval.

        Characteristics:
        - Several declined transactions
        - Testing card limits
        - Followed by approved transaction
        - Rapid succession
        """
        transactions = []
        num_patterns = count // 4  # Each pattern generates 4 transactions

        for _ in range(num_patterns):
            customer = self.customers.sample(1).iloc[0]

            base_timestamp = self.generator._generate_timestamp()

            # Generate 3 declined + 1 approved
            for i in range(min(4, count - len(transactions))):
                timestamp = base_timestamp + timedelta(minutes=i * 2)

                # Escalating amounts
                amount = np.random.uniform(100, 500) + (i * 100)

                merchant_category = np.random.choice(
                    self.config['transactions']['merchant_categories']
                )

                transaction_type = 'online' if np.random.random() < 0.8 else 'in_person'
                transaction_state = np.random.choice(self.config['geography']['us_states'])
                transaction_country = 'US'

                device_fingerprint = self.generator._generate_device_fingerprint()
                ip_address = self.generator._generate_ip_address(transaction_country)

                merchant_id = self.generator._generate_merchant_id(merchant_category)

                # First 3 declined, last one approved
                response_code = 'DECLINED' if i < 3 else 'APPROVED'

                transactions.append({
                    'customer_id': customer['customer_id'],
                    'card_hash': customer['card_hash'],
                    'card_type': customer['card_type'],
                    'timestamp': timestamp,
                    'amount': round(amount, 2),
                    'merchant_id': merchant_id,
                    'merchant_category': merchant_category,
                    'transaction_type': transaction_type,
                    'transaction_state': transaction_state,
                    'transaction_country': transaction_country,
                    'device_fingerprint': device_fingerprint,
                    'ip_address': ip_address,
                    'response_code': response_code,
                    'age_group': customer['age_group'],
                    'account_age_months': customer['account_age_months'],
                    'is_fraud': 1
                })

        return transactions[:count]

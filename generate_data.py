#!/usr/bin/env python3
"""
Synthetic Credit Card Fraud Detection Data Generator

Command-line interface for generating synthetic transaction data.
"""

import argparse
import yaml
import sys
import os
from datetime import datetime
import json

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from transaction_generator import TransactionGenerator


def load_config(config_path: str = 'config.yaml') -> dict:
    """Load configuration from YAML file."""
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        return config
    except FileNotFoundError:
        print(f"Error: Configuration file '{config_path}' not found.")
        sys.exit(1)
    except yaml.YAMLError as e:
        print(f"Error parsing configuration file: {e}")
        sys.exit(1)


def print_summary(stats: dict):
    """Print summary statistics."""
    print("\n" + "=" * 60)
    print("DATASET SUMMARY STATISTICS")
    print("=" * 60)

    print(f"\nTotal Transactions: {stats['total_transactions']:,}")
    print(f"Fraudulent Transactions: {stats['fraud_count']:,}")
    print(f"Fraud Rate: {stats['fraud_rate']:.4f} ({stats['fraud_rate']*100:.2f}%)")

    print(f"\nDate Range:")
    print(f"  Start: {stats['date_range']['start']}")
    print(f"  End: {stats['date_range']['end']}")

    print(f"\nAmount Statistics:")
    print(f"  Mean: ${stats['amount_stats']['mean']:.2f}")
    print(f"  Median: ${stats['amount_stats']['median']:.2f}")
    print(f"  Std Dev: ${stats['amount_stats']['std']:.2f}")
    print(f"  Min: ${stats['amount_stats']['min']:.2f}")
    print(f"  Max: ${stats['amount_stats']['max']:.2f}")

    print(f"\nUnique Customers: {stats['unique_customers']:,}")
    print(f"Unique Merchants: {stats['unique_merchants']:,}")

    print(f"\nTransaction Types:")
    for txn_type, count in stats['transaction_types'].items():
        print(f"  {txn_type}: {count:,}")

    print(f"\nTop 5 Merchant Categories:")
    for category, count in stats['top_merchant_categories'].items():
        print(f"  {category}: {count:,}")

    print(f"\nResponse Codes:")
    for code, count in stats['response_codes'].items():
        print(f"  {code}: {count:,}")

    print("\n" + "=" * 60)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Generate synthetic credit card transaction data for fraud detection',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate with default configuration
  python generate_data.py

  # Generate with custom configuration
  python generate_data.py --config custom_config.yaml

  # Generate with custom parameters
  python generate_data.py --num-transactions 50000 --fraud-rate 0.005

  # Generate and save sample only
  python generate_data.py --num-transactions 1000 --output-dir ./samples
        """
    )

    parser.add_argument(
        '--config',
        type=str,
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )

    parser.add_argument(
        '--num-transactions',
        type=int,
        help='Number of transactions to generate (overrides config)'
    )

    parser.add_argument(
        '--fraud-rate',
        type=float,
        help='Fraud rate as decimal (e.g., 0.003 for 0.3%%) (overrides config)'
    )

    parser.add_argument(
        '--output-dir',
        type=str,
        help='Output directory (overrides config)'
    )

    parser.add_argument(
        '--seed',
        type=int,
        help='Random seed for reproducibility (overrides config)'
    )

    parser.add_argument(
        '--no-save',
        action='store_true',
        help='Generate data but do not save to disk'
    )

    parser.add_argument(
        '--summary-only',
        action='store_true',
        help='Only print summary statistics, do not save full dataset'
    )

    args = parser.parse_args()

    # Load configuration
    print(f"Loading configuration from: {args.config}")
    config = load_config(args.config)

    # Override with command-line arguments
    if args.num_transactions:
        config['dataset']['num_transactions'] = args.num_transactions

    if args.fraud_rate:
        config['dataset']['fraud_rate'] = args.fraud_rate

    if args.output_dir:
        config['general']['output_dir'] = args.output_dir

    if args.seed:
        config['general']['random_seed'] = args.seed

    # Print configuration
    print("\n" + "=" * 60)
    print("CONFIGURATION")
    print("=" * 60)
    print(f"Transactions to generate: {config['dataset']['num_transactions']:,}")
    print(f"Target fraud rate: {config['dataset']['fraud_rate']:.4f} ({config['dataset']['fraud_rate']*100:.2f}%)")
    print(f"Number of customers: {config['customers']['num_customers']:,}")
    print(f"Random seed: {config['general']['random_seed']}")
    print(f"Output directory: {config['general']['output_dir']}")
    print(f"Output formats: {', '.join(config['general']['output_formats'])}")
    print("=" * 60 + "\n")

    # Initialize generator
    print("Initializing transaction generator...")
    generator = TransactionGenerator(config)

    # Generate data
    print("\nStarting data generation...\n")
    start_time = datetime.now()

    df = generator.generate_transactions()

    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()

    print(f"\nGeneration completed in {duration:.2f} seconds")
    print(f"Average: {config['dataset']['num_transactions'] / duration:.0f} transactions/second")

    # Get summary statistics
    stats = generator.get_summary_statistics(df)

    # Print summary
    print_summary(stats)

    # Save data
    if not args.no_save and not args.summary_only:
        print("\nSaving dataset...")
        generator.save_dataset(df)
        print("\nDataset saved successfully!")

    # Save sample if generating large dataset
    if config['dataset']['num_transactions'] > 1000 and not args.no_save:
        print("\nSaving sample dataset (first 1000 rows)...")
        sample_dir = os.path.join(config['general']['output_dir'], 'samples')
        os.makedirs(sample_dir, exist_ok=True)

        sample_df = df.head(1000)
        sample_path = os.path.join(sample_dir, 'sample_1000.csv')
        sample_df.to_csv(sample_path, index=False)
        print(f"Sample saved to: {sample_path}")

    print("\n✓ All done!\n")


if __name__ == '__main__':
    main()

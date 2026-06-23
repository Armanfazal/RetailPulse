# ============================================================
# RetailPulse - Data Loader
# This script generates sample retail data so you can
# start immediately without downloading anything!
# ============================================================

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_retail_data(n_customers=1000, n_transactions=50000, seed=42):
    """
    Generates realistic synthetic retail data.
    You can replace this with real Kaggle data later.
    """
    np.random.seed(seed)
    print("Generating sample retail data...")

    # --- Date range: last 2 years ---
    end_date   = datetime(2024, 12, 31)
    start_date = datetime(2023, 1, 1)
    date_range = (end_date - start_date).days

    # --- Products ---
    products = {
        'P001': ('Electronics',   299.99),
        'P002': ('Clothing',       49.99),
        'P003': ('Food',            9.99),
        'P004': ('Books',          19.99),
        'P005': ('Home & Garden',  79.99),
        'P006': ('Toys',           34.99),
        'P007': ('Sports',         89.99),
        'P008': ('Beauty',         24.99),
    }

    # --- Generate transactions ---
    customer_ids  = [f'C{str(i).zfill(4)}' for i in range(1, n_customers + 1)]
    invoice_ids   = [f'INV{str(i).zfill(6)}' for i in range(1, n_transactions + 1)]
    product_ids   = list(products.keys())

    data = {
        'InvoiceNo':   invoice_ids,
        'CustomerID':  np.random.choice(customer_ids, n_transactions),
        'StockCode':   np.random.choice(product_ids, n_transactions),
        'InvoiceDate': [
            start_date + timedelta(days=np.random.randint(0, date_range))
            for _ in range(n_transactions)
        ],
        'Quantity': np.random.randint(1, 10, n_transactions),
        'Country':  np.random.choice(
            ['India', 'UK', 'Germany', 'France', 'USA'],
            n_transactions,
            p=[0.4, 0.3, 0.1, 0.1, 0.1]
        ),
    }

    df = pd.DataFrame(data)

    # Add Description and Price from product lookup
    df['Description'] = df['StockCode'].map({k: v[0] for k, v in products.items()})
    df['UnitPrice']   = df['StockCode'].map({k: v[1] for k, v in products.items()})

    # Add some noise to price (±10%)
    df['UnitPrice'] = df['UnitPrice'] * np.random.uniform(0.9, 1.1, len(df))
    df['UnitPrice'] = df['UnitPrice'].round(2)

    # Add missing values (realistic!)
    missing_idx = np.random.choice(df.index, size=int(0.02 * len(df)), replace=False)
    df.loc[missing_idx, 'CustomerID'] = np.nan

    # Sort by date
    df = df.sort_values('InvoiceDate').reset_index(drop=True)

    # --- Save ---
    os.makedirs('data/raw', exist_ok=True)
    filepath = 'data/raw/retail_sales.csv'
    df.to_csv(filepath, index=False)

    print(f"  Saved {len(df):,} transactions to '{filepath}'")
    print(f"  Customers : {df['CustomerID'].nunique():,}")
    print(f"  Products  : {df['StockCode'].nunique()}")
    print(f"  Date range: {df['InvoiceDate'].min().date()} → {df['InvoiceDate'].max().date()}")
    print()
    return df


if __name__ == '__main__':
    df = generate_retail_data()
    print("Data generation complete! Now open notebooks/01_EDA.ipynb")

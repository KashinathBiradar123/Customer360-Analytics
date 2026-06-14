"""
Extract step of the Customer 360 Analytics pipeline.

Reads the four source CSV files:
    - customers.csv         (CustomerID, Name, Age, City)
    - orders.csv             (OrderID, CustomerID, Amount, OrderDate)
    - website_activity.csv   (CustomerID, Visits)
    - support_tickets.csv    (CustomerID, Tickets)
"""

import logging

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def extract(data_dir: str) -> dict:
    """
    Extract all Customer 360 source files from a directory.

    Args:
        data_dir: Directory containing customers.csv, orders.csv,
                  website_activity.csv, support_tickets.csv

    Returns:
        Dict of {source_name: DataFrame}
    """
    sources = {
        "customers": "customers.csv",
        "orders": "orders.csv",
        "website_activity": "website_activity.csv",
        "support_tickets": "support_tickets.csv",
    }

    data = {}
    for name, filename in sources.items():
        path = f"{data_dir}/{filename}"
        logger.info("Extracting %s from %s", name, path)
        df = pd.read_csv(path)
        logger.info("  -> %s rows, %s columns", f"{len(df):,}", len(df.columns))
        data[name] = df

    return data


if __name__ == "__main__":
    raw = extract("../data")
    for name, df in raw.items():
        print(f"\n=== {name} ===")
        print(df.head())

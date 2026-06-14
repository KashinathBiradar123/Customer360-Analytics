"""
Generate synthetic source data for the Customer 360 Analytics Platform:

    - customers.csv         (CustomerID, Name, Age, City)
    - orders.csv            (OrderID, CustomerID, Amount, OrderDate)
    - website_activity.csv  (CustomerID, Visits)
    - support_tickets.csv   (CustomerID, Tickets)

This mirrors the structure you'd get from splitting a Kaggle "Customer
Personality Analysis" style dataset into separate source systems, and lets
you run the ETL pipeline end-to-end without downloading anything.

Usage:
    python generate_sample_data.py --customers 300 --output .
"""

import argparse
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

FIRST_NAMES = [
    "Rahul", "Amit", "Priya", "Sneha", "Vikram", "Anjali", "Rohan", "Neha",
    "Karan", "Pooja", "Arjun", "Divya", "Suresh", "Kavita", "Manish", "Ritu",
    "Sanjay", "Meera", "Vivek", "Anita", "Rajesh", "Shreya", "Ajay", "Nisha",
    "Deepak", "Swati", "Gaurav", "Preeti", "Nikhil", "Aarti",
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Gupta", "Kumar", "Singh", "Rao", "Reddy",
    "Mehta", "Joshi", "Nair", "Iyer", "Desai", "Kapoor", "Chopra",
]

CITIES = [
    "Pune", "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
    "Kolkata", "Ahmedabad", "Jaipur", "Lucknow", "Nagpur", "Surat",
]


def generate_customers(n_customers: int, rng: np.random.Generator) -> pd.DataFrame:
    customer_ids = np.arange(1001, 1001 + n_customers)
    names = [
        f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
        for _ in range(n_customers)
    ]
    ages = rng.integers(18, 65, size=n_customers)
    cities = rng.choice(CITIES, size=n_customers)

    df = pd.DataFrame({
        "CustomerID": customer_ids,
        "Name": names,
        "Age": ages,
        "City": cities,
    })

    # Inject a few missing cities and duplicate rows for cleaning practice
    df.loc[df.sample(frac=0.02, random_state=1).index, "City"] = np.nan
    dup_sample = df.sample(frac=0.01, random_state=2)
    df = pd.concat([df, dup_sample], ignore_index=True)

    return df


def generate_orders(customer_ids: np.ndarray, rng: np.random.Generator) -> pd.DataFrame:
    today = datetime(2026, 6, 14)
    start_date = today - timedelta(days=365)

    rows = []
    order_num = 1
    for cust_id in customer_ids:
        # Most customers have 0-15 orders; some are inactive (0 orders)
        n_orders = int(rng.choice([0, 1, 2, 3, 5, 8, 12, 15], p=[0.05, 0.1, 0.15, 0.2, 0.2, 0.15, 0.1, 0.05]))
        for _ in range(n_orders):
            days_ago = int(rng.integers(0, 365))
            order_date = today - timedelta(days=days_ago)
            amount = round(float(rng.uniform(200, 8000)), 2)
            rows.append({
                "OrderID": f"O{order_num:05d}",
                "CustomerID": cust_id,
                "Amount": amount,
                "OrderDate": order_date.strftime("%Y-%m-%d"),
            })
            order_num += 1

    df = pd.DataFrame(rows)
    return df


def generate_website_activity(customer_ids: np.ndarray, rng: np.random.Generator) -> pd.DataFrame:
    visits = rng.integers(0, 60, size=len(customer_ids))
    return pd.DataFrame({"CustomerID": customer_ids, "Visits": visits})


def generate_support_tickets(customer_ids: np.ndarray, rng: np.random.Generator) -> pd.DataFrame:
    # Most customers raise 0-2 tickets; a few raise more
    tickets = rng.choice([0, 1, 2, 3, 4, 5], size=len(customer_ids), p=[0.45, 0.25, 0.15, 0.08, 0.04, 0.03])
    return pd.DataFrame({"CustomerID": customer_ids, "Tickets": tickets})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate synthetic Customer 360 source data")
    parser.add_argument("--customers", type=int, default=300, help="Number of customers to generate")
    parser.add_argument("--output", default=".", help="Output directory")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    rng = np.random.default_rng(args.seed)

    customers_df = generate_customers(args.customers, rng)
    base_customer_ids = customers_df["CustomerID"].unique()

    orders_df = generate_orders(base_customer_ids, rng)
    activity_df = generate_website_activity(base_customer_ids, rng)
    tickets_df = generate_support_tickets(base_customer_ids, rng)

    customers_df.to_csv(f"{args.output}/customers.csv", index=False)
    orders_df.to_csv(f"{args.output}/orders.csv", index=False)
    activity_df.to_csv(f"{args.output}/website_activity.csv", index=False)
    tickets_df.to_csv(f"{args.output}/support_tickets.csv", index=False)

    print(f"customers.csv:        {len(customers_df):,} rows")
    print(f"orders.csv:           {len(orders_df):,} rows")
    print(f"website_activity.csv: {len(activity_df):,} rows")
    print(f"support_tickets.csv:  {len(tickets_df):,} rows")

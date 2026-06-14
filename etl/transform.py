"""
Transform step of the Customer 360 Analytics pipeline.

Cleans the four source datasets and builds:
    - dim_customer            (customer dimension)
    - fact_orders              (order-grain fact table, for trend analysis)
    - fact_customer_activity   (one row per customer: orders, revenue, visits, tickets)
    - customer360              (wide, BI-ready table with CLV, churn flag, segment)
"""

import logging
from datetime import datetime

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

CHURN_THRESHOLD_DAYS = 90
HIGH_VALUE_THRESHOLD = 50000
MEDIUM_VALUE_THRESHOLD = 10000


def clean_data(data: dict) -> dict:
    """Clean all four source DataFrames: drop duplicates, fill nulls, fix types."""
    customers = data["customers"].drop_duplicates(subset=["CustomerID"]).copy()
    customers["City"] = customers["City"].fillna("Unknown")
    customers["Name"] = customers["Name"].fillna("Unknown")

    orders = data["orders"].drop_duplicates().copy()
    orders["OrderDate"] = pd.to_datetime(orders["OrderDate"])
    orders = orders.dropna(subset=["CustomerID", "Amount"])

    activity = data["website_activity"].drop_duplicates(subset=["CustomerID"]).copy()
    activity["Visits"] = activity["Visits"].fillna(0)

    tickets = data["support_tickets"].drop_duplicates(subset=["CustomerID"]).copy()
    tickets["Tickets"] = tickets["Tickets"].fillna(0)

    logger.info("Cleaned customers: %s rows", f"{len(customers):,}")
    logger.info("Cleaned orders:    %s rows", f"{len(orders):,}")
    logger.info("Cleaned activity:  %s rows", f"{len(activity):,}")
    logger.info("Cleaned tickets:   %s rows", f"{len(tickets):,}")

    return {
        "customers": customers,
        "orders": orders,
        "website_activity": activity,
        "support_tickets": tickets,
    }


def build_dim_customer(customers: pd.DataFrame) -> pd.DataFrame:
    """Build the Customer dimension with a surrogate key."""
    dim = customers[["CustomerID", "Name", "City", "Age"]].reset_index(drop=True)
    dim.insert(0, "customer_key", range(1, len(dim) + 1))
    dim = dim.rename(columns={
        "CustomerID": "customer_id", "Name": "name", "City": "city", "Age": "age",
    })
    return dim


def build_fact_orders(orders: pd.DataFrame, dim_customer: pd.DataFrame) -> pd.DataFrame:
    """Build an order-grain fact table keyed by customer_key (for trend analysis)."""
    fact = orders.merge(
        dim_customer[["customer_key", "customer_id"]],
        left_on="CustomerID", right_on="customer_id", how="left",
    )
    fact = fact.rename(columns={
        "OrderID": "order_id", "Amount": "amount", "OrderDate": "order_date",
    })
    return fact[["order_id", "customer_key", "amount", "order_date"]]


def build_order_summary(orders: pd.DataFrame) -> pd.DataFrame:
    """Aggregate orders per customer: total orders, revenue, last order date."""
    summary = (
        orders.groupby("CustomerID")
        .agg(
            total_orders=("OrderID", "count"),
            revenue=("Amount", "sum"),
            last_order_date=("OrderDate", "max"),
        )
        .reset_index()
    )
    return summary


def build_activity_summary(activity: pd.DataFrame) -> pd.DataFrame:
    """Aggregate website visits per customer."""
    return activity.groupby("CustomerID", as_index=False)["Visits"].sum()


def build_ticket_summary(tickets: pd.DataFrame) -> pd.DataFrame:
    """Aggregate support tickets per customer."""
    return tickets.groupby("CustomerID", as_index=False)["Tickets"].sum()


def build_fact_customer_activity(
    dim_customer: pd.DataFrame,
    order_summary: pd.DataFrame,
    activity_summary: pd.DataFrame,
    ticket_summary: pd.DataFrame,
) -> pd.DataFrame:
    """Build a one-row-per-customer activity fact table."""
    fact = dim_customer[["customer_key", "customer_id"]].copy()

    fact = fact.merge(order_summary, left_on="customer_id", right_on="CustomerID", how="left")
    fact = fact.merge(activity_summary, left_on="customer_id", right_on="CustomerID", how="left")
    fact = fact.merge(ticket_summary, left_on="customer_id", right_on="CustomerID", how="left")

    fact["total_orders"] = fact["total_orders"].fillna(0).astype(int)
    fact["revenue"] = fact["revenue"].fillna(0.0)
    fact["Visits"] = fact["Visits"].fillna(0).astype(int)
    fact["Tickets"] = fact["Tickets"].fillna(0).astype(int)

    fact = fact.rename(columns={"Visits": "visits", "Tickets": "tickets"})

    return fact[[
        "customer_key", "total_orders", "revenue", "visits", "tickets", "last_order_date",
    ]]


def segment(revenue: float) -> str:
    """Classify a customer by revenue into a value segment."""
    if revenue > HIGH_VALUE_THRESHOLD:
        return "High Value"
    elif revenue > MEDIUM_VALUE_THRESHOLD:
        return "Medium Value"
    return "Low Value"


def build_customer360(dim_customer: pd.DataFrame, fact_activity: pd.DataFrame) -> pd.DataFrame:
    """
    Build the wide Customer 360 table: customer attributes + activity metrics
    + CLV + churn flag + value segment.
    """
    df = dim_customer.merge(fact_activity, on="customer_key", how="left")

    df["CLV"] = df["revenue"] * df["total_orders"]

    today = pd.Timestamp(datetime(2026, 6, 14))
    df["days_since_last_order"] = (today - df["last_order_date"]).dt.days
    # Customers with no orders at all: treat as long-since-churned
    df["days_since_last_order"] = df["days_since_last_order"].fillna(9999).astype(int)

    df["churn_flag"] = df["days_since_last_order"] > CHURN_THRESHOLD_DAYS
    df["segment"] = df["revenue"].apply(segment)

    return df


def transform(data: dict) -> dict:
    """Run the full transformation pipeline and return all output tables."""
    data = clean_data(data)

    dim_customer = build_dim_customer(data["customers"])
    fact_orders = build_fact_orders(data["orders"], dim_customer)

    order_summary = build_order_summary(data["orders"])
    activity_summary = build_activity_summary(data["website_activity"])
    ticket_summary = build_ticket_summary(data["support_tickets"])

    fact_customer_activity = build_fact_customer_activity(
        dim_customer, order_summary, activity_summary, ticket_summary,
    )

    customer360 = build_customer360(dim_customer, fact_customer_activity)

    logger.info("dim_customer:            %s rows", f"{len(dim_customer):,}")
    logger.info("fact_orders:              %s rows", f"{len(fact_orders):,}")
    logger.info("fact_customer_activity:   %s rows", f"{len(fact_customer_activity):,}")
    logger.info("customer360:              %s rows", f"{len(customer360):,}")

    return {
        "dim_customer": dim_customer,
        "fact_orders": fact_orders,
        "fact_customer_activity": fact_customer_activity,
        "customer360": customer360,
    }

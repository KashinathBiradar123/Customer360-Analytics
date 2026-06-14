# Customer 360 Analytics Platform

A unified **Customer 360** view built with **Python**, **SQL**, and
**BigQuery** -- combining customer profile, order, website activity, and
support ticket data into a single analytics-ready table with **CLV**,
**churn risk**, and **value segmentation**.

```
customers.csv   orders.csv   website_activity.csv   support_tickets.csv
        \           |                |                    /
         \          |                |                   /
          ------------ Python ETL (extract -> transform -> load) ------
                              |
                  Data Cleaning & Aggregation
                              |
                     BigQuery (customer360_dw)
                              |
        dim_customer | fact_orders | fact_customer_activity | customer360
                              |
                     SQL Analytics Queries
                              |
                Power BI / Looker Studio Dashboard
```

## Customer 360 Model

| Table                     | Grain               | Key columns |
|---------------------------|---------------------|-------------|
| `dim_customer`             | One row per customer | `customer_key`, `customer_id`, `name`, `city`, `age` |
| `fact_orders`               | One row per order    | `order_id`, `customer_key`, `amount`, `order_date` |
| `fact_customer_activity`    | One row per customer | `customer_key`, `total_orders`, `revenue`, `visits`, `tickets`, `last_order_date` |
| `customer360`               | One row per customer | all of the above + `CLV`, `days_since_last_order`, `churn_flag`, `segment` |

**Derived metrics:**

- **CLV** = `revenue * total_orders`
- **churn_flag** = `True` if `days_since_last_order > 90`
- **segment** = High Value (revenue > 50,000) / Medium Value (> 10,000) / Low Value

## Project Structure

```
Customer360-Analytics/
|
|-- data/
|   |-- generate_sample_data.py     # creates synthetic source files
|   |-- customers.csv
|   |-- orders.csv
|   |-- website_activity.csv
|   |-- support_tickets.csv
|   `-- processed/                  # local output tables (CSV)
|
|-- sql/
|   |-- create_tables.sql           # BigQuery DDL
|   |-- validation.sql              # data quality checks
|   `-- analytics.sql               # KPI / dashboard queries
|
|-- etl/
|   |-- extract.py                  # Step 1: read source CSVs
|   |-- transform.py                # Step 2: clean + build Customer 360 model
|   |-- load.py                     # Step 3: load to BigQuery or local CSV
|   `-- main.py                     # orchestrates extract -> transform -> load
|
|-- dashboard/
|   |-- generate_dashboard.py       # builds the dashboard screenshot
|   `-- screenshots/
|       `-- customer360_dashboard.png
|
|-- requirements.txt
`-- README.md
```

## Setup

1. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Get source data**

   - Recommended starting point: [Kaggle Customer Personality Analysis](https://www.kaggle.com/datasets/imakash3011/customer-personality-analysis)
     -- split into customer / order / activity / ticket files matching the
     columns below.
   - Or generate a synthetic dataset for testing without downloading anything:

     ```bash
     cd data
     python generate_sample_data.py --customers 300 --output .
     ```

   Expected columns:

   | File | Columns |
   |------|---------|
   | `customers.csv` | `CustomerID, Name, Age, City` |
   | `orders.csv` | `OrderID, CustomerID, Amount, OrderDate` |
   | `website_activity.csv` | `CustomerID, Visits` |
   | `support_tickets.csv` | `CustomerID, Tickets` |

## Running the Pipeline

### Option A -- Local only (no BigQuery needed)

Writes `dim_customer`, `fact_orders`, `fact_customer_activity`, and
`customer360` as CSV files to `data/processed/`.

```bash
cd etl
python main.py --input ../data
```

### Option B -- Load into BigQuery

1. Create a Google Cloud project and enable the BigQuery API.
2. Create a service account with BigQuery Data Editor + Job User roles, and
   download its JSON key.
3. Authenticate:

   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
   ```

4. Run the pipeline:

   ```bash
   cd etl
   python main.py --input ../data --project YOUR_GCP_PROJECT_ID
   ```

   This creates the `customer360_dw` dataset (if it doesn't exist) and loads
   `dim_customer`, `fact_orders`, `fact_customer_activity`, and `customer360`.

   To create tables with explicit schemas first, run `sql/create_tables.sql`
   in the BigQuery console before loading.

## Validation

`sql/validation.sql` checks for:

- Null/orphaned `customer_key` values across fact tables
- Duplicate customers in `dim_customer` / `customer360`
- Revenue totals matching between `fact_orders` and `fact_customer_activity`
- CLV consistency (`CLV == revenue * total_orders`)
- Every customer having a `segment` and `churn_flag`

## Analytics

`sql/analytics.sql` contains ready-to-use queries for:

- Top 10 customers by revenue
- Segment distribution (with revenue per segment)
- Churn analysis (counts, % of customers, revenue at risk)
- Monthly revenue trend
- Revenue by city
- Overall KPIs (customers, revenue, avg CLV, churn rate)
- Support ticket / engagement load by segment

## Dashboard

A sample dashboard generated from the synthetic dataset:

![Customer 360 Dashboard](dashboard/screenshots/customer360_dashboard.png)

It includes:

- KPI cards: Total Customers, Total Revenue, Avg CLV, Churn Rate
- Monthly revenue trend
- Customer segment distribution (donut)
- Churn risk distribution (donut)
- Top 10 customers by revenue
- Revenue by city

To regenerate after running the pipeline:

```bash
cd dashboard
python generate_dashboard.py
```

Connect Power BI or Looker Studio to `customer360_dw` to build the live
version against BigQuery.

## Resume Summary

> **Customer 360 Analytics Platform** | SQL, Python, BigQuery
> - Integrated customer, order, web activity, and support data into a unified Customer 360 model using dimensional data warehouse design.
> - Built automated ETL pipelines in Python and SQL to generate customer segmentation, retention, CLV, and churn analytics datasets.
> - Loaded curated datasets into BigQuery and developed KPI-ready reporting layers for customer insights.
> - Created interactive dashboards to monitor customer behavior, revenue contribution, and churn trends.

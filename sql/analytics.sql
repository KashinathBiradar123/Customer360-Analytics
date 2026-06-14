-- =====================================================================
-- Customer 360 Analytics Platform -- Analytics Queries
-- =====================================================================

-- ---------------------------------------------------------------------
-- Top 10 customers by revenue
-- ---------------------------------------------------------------------
SELECT
  customer_id,
  name,
  revenue,
  total_orders,
  CLV
FROM `customer360_dw.customer360`
ORDER BY revenue DESC
LIMIT 10;

-- ---------------------------------------------------------------------
-- Segment distribution
-- ---------------------------------------------------------------------
SELECT
  segment,
  COUNT(*) AS num_customers,
  SUM(revenue) AS segment_revenue
FROM `customer360_dw.customer360`
GROUP BY segment
ORDER BY segment_revenue DESC;

-- ---------------------------------------------------------------------
-- Churn analysis
-- ---------------------------------------------------------------------
SELECT
  churn_flag,
  COUNT(*) AS num_customers,
  ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_customers,
  SUM(revenue) AS revenue
FROM `customer360_dw.customer360`
GROUP BY churn_flag;

-- ---------------------------------------------------------------------
-- Monthly revenue trend (from order-grain fact table)
-- ---------------------------------------------------------------------
SELECT
  EXTRACT(YEAR FROM order_date) AS year,
  EXTRACT(MONTH FROM order_date) AS month,
  SUM(amount) AS revenue,
  COUNT(*) AS num_orders
FROM `customer360_dw.fact_orders`
GROUP BY year, month
ORDER BY year, month;

-- ---------------------------------------------------------------------
-- Revenue by city
-- ---------------------------------------------------------------------
SELECT
  city,
  SUM(revenue) AS revenue,
  COUNT(*) AS num_customers
FROM `customer360_dw.customer360`
GROUP BY city
ORDER BY revenue DESC;

-- ---------------------------------------------------------------------
-- Overall KPIs
-- ---------------------------------------------------------------------
SELECT
  COUNT(*) AS total_customers,
  SUM(revenue) AS total_revenue,
  ROUND(AVG(CLV), 2) AS avg_clv,
  ROUND(100 * SUM(CASE WHEN churn_flag THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM `customer360_dw.customer360`;

-- ---------------------------------------------------------------------
-- Support ticket load by segment (engagement/risk view)
-- ---------------------------------------------------------------------
SELECT
  segment,
  ROUND(AVG(tickets), 2) AS avg_tickets,
  ROUND(AVG(visits), 2) AS avg_visits
FROM `customer360_dw.customer360`
GROUP BY segment
ORDER BY avg_tickets DESC;

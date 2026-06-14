-- =====================================================================
-- Customer 360 Analytics Platform -- Validation Queries
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. Null / missing customer_key checks
--    (should return 0 if every fact row maps to a dimension row)
-- ---------------------------------------------------------------------
SELECT COUNT(*) AS null_customer_keys_orders
FROM `customer360_dw.fact_orders`
WHERE customer_key IS NULL;

SELECT COUNT(*) AS null_customer_keys_activity
FROM `customer360_dw.fact_customer_activity`
WHERE customer_key IS NULL;

-- ---------------------------------------------------------------------
-- 2. Duplicate customer_key check in dim_customer / customer360
--    (should return zero rows -- each customer should appear once)
-- ---------------------------------------------------------------------
SELECT customer_key, COUNT(*) AS occurrences
FROM `customer360_dw.dim_customer`
GROUP BY customer_key
HAVING COUNT(*) > 1;

SELECT customer_key, COUNT(*) AS occurrences
FROM `customer360_dw.customer360`
GROUP BY customer_key
HAVING COUNT(*) > 1;

-- ---------------------------------------------------------------------
-- 3. Orphan checks: fact rows referencing missing dimension keys
--    (should return zero rows)
-- ---------------------------------------------------------------------
SELECT f.order_id
FROM `customer360_dw.fact_orders` f
LEFT JOIN `customer360_dw.dim_customer` c ON f.customer_key = c.customer_key
WHERE c.customer_key IS NULL;

SELECT f.customer_key
FROM `customer360_dw.fact_customer_activity` f
LEFT JOIN `customer360_dw.dim_customer` c ON f.customer_key = c.customer_key
WHERE c.customer_key IS NULL;

-- ---------------------------------------------------------------------
-- 4. Revenue validation: fact_orders total vs fact_customer_activity total
--    The two totals should match (within rounding).
-- ---------------------------------------------------------------------
SELECT SUM(amount) AS orders_total_revenue
FROM `customer360_dw.fact_orders`;

SELECT SUM(revenue) AS activity_total_revenue
FROM `customer360_dw.fact_customer_activity`;

-- ---------------------------------------------------------------------
-- 5. CLV sanity check: CLV should equal revenue * total_orders
--    (should return zero rows for a correctly built customer360 table)
-- ---------------------------------------------------------------------
SELECT customer_id, revenue, total_orders, CLV
FROM `customer360_dw.customer360`
WHERE ABS(CLV - (revenue * total_orders)) > 0.01;

-- ---------------------------------------------------------------------
-- 6. Segment / churn coverage check
--    (should return zero rows -- every customer should have a segment
--     and a non-null churn flag)
-- ---------------------------------------------------------------------
SELECT customer_id
FROM `customer360_dw.customer360`
WHERE segment IS NULL OR churn_flag IS NULL;

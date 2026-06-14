-- =====================================================================
-- Customer 360 Analytics Platform -- Table DDL (BigQuery)
-- =====================================================================
-- Run this after creating the dataset, e.g.:
--   bq mk --dataset YOUR_PROJECT:customer360_dw
-- or in BigQuery console:
--   CREATE SCHEMA IF NOT EXISTS `your_project.customer360_dw`;
-- =====================================================================

-- ---------------------------------------------------------------------
-- Dimension: Customer
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `customer360_dw.dim_customer` (
  customer_key INT64  NOT NULL,
  customer_id  INT64  NOT NULL,
  name         STRING,
  city         STRING,
  age          INT64
);

-- ---------------------------------------------------------------------
-- Fact: Orders (order grain -- one row per order, for trend analysis)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `customer360_dw.fact_orders` (
  order_id     STRING  NOT NULL,
  customer_key INT64,
  amount       NUMERIC,
  order_date   DATE
);

-- ---------------------------------------------------------------------
-- Fact: Customer Activity (customer grain -- one row per customer)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `customer360_dw.fact_customer_activity` (
  customer_key    INT64 NOT NULL,
  total_orders    INT64,
  revenue         NUMERIC,
  visits          INT64,
  tickets         INT64,
  last_order_date DATE
);

-- ---------------------------------------------------------------------
-- Customer 360: wide, BI-ready table (customer grain)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `customer360_dw.customer360` (
  customer_key           INT64   NOT NULL,
  customer_id            INT64   NOT NULL,
  name                   STRING,
  city                   STRING,
  age                    INT64,
  total_orders           INT64,
  revenue                NUMERIC,
  visits                 INT64,
  tickets                INT64,
  last_order_date        DATE,
  CLV                    NUMERIC,
  days_since_last_order  INT64,
  churn_flag             BOOL,
  segment                STRING
);

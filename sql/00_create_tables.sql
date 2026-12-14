-- 00_create_tables.sql
-- Schema for the retail sales performance dashboard, BigQuery (Standard SQL).
--
-- The CSVs in data/ load into these tables. Load with e.g.:
--   bq load --autodetect --source_format=CSV \
--     your-project.retail.orders data/orders.csv
-- or the BigQuery console: Create table > Upload > CSV, autodetect schema,
-- header rows to skip = 1. The DDL below pins the types explicitly so the
-- queries in 01–06 run as written.
--
-- Dataset name used throughout: `retail`. Replace with your dataset, or run
-- the queries with the dataset set as the default in the console.

CREATE SCHEMA IF NOT EXISTS `retail`
OPTIONS (description = 'Retail sales performance dashboard — synthetic sample data matching the thelook_ecommerce schema');

CREATE OR REPLACE TABLE `retail.orders` (
  order_id INT64 NOT NULL,
  user_id INT64,
  status STRING,            -- Complete | Returned | Cancelled
  gender STRING,
  created_at DATE,
  returned_at DATE,
  shipped_at DATE,
  delivered_at DATE,
  num_of_item INT64,
  store_id INT64            -- extension: thelook_ecommerce has no stores
);

CREATE OR REPLACE TABLE `retail.order_items` (
  id INT64 NOT NULL,
  order_id INT64,
  user_id INT64,
  product_id INT64,
  inventory_item_id INT64,  -- NULL for Returned/Cancelled items (unit went back on the shelf)
  status STRING,            -- Complete | Returned | Cancelled
  created_at DATE,
  shipped_at DATE,
  delivered_at DATE,
  returned_at DATE,
  sale_price NUMERIC,       -- net price actually paid (after discount)
  discount_amount NUMERIC,  -- extension: discount given on this item
  promo_id STRING           -- extension: promo active for this item's category on this date
);

CREATE OR REPLACE TABLE `retail.products` (
  id INT64 NOT NULL,
  cost NUMERIC,
  category STRING,
  name STRING,
  brand STRING,
  retail_price NUMERIC,     -- list price (before discount)
  department STRING,
  sku STRING,
  distribution_center_id INT64
);

CREATE OR REPLACE TABLE `retail.inventory_items` (
  id INT64 NOT NULL,
  product_id INT64,
  created_at DATE,
  sold_at DATE,             -- NULL until the unit is sold in a Complete order
  cost NUMERIC,
  product_category STRING,
  product_name STRING,
  product_brand STRING,
  product_retail_price NUMERIC,
  product_department STRING,
  product_sku STRING,
  product_distribution_center_id INT64
);

CREATE OR REPLACE TABLE `retail.distribution_centers` (
  id INT64 NOT NULL,
  name STRING,
  latitude FLOAT64,
  longitude FLOAT64,
  region STRING             -- extension: Northeast | Southeast | Midwest | Southwest | West
);

CREATE OR REPLACE TABLE `retail.stores` (
  id INT64 NOT NULL,
  name STRING,
  region STRING,
  distribution_center_id INT64,
  city STRING,
  state STRING
);

CREATE OR REPLACE TABLE `retail.promo_calendar` (
  promo_id STRING NOT NULL,
  promo_name STRING,
  start_date DATE,
  end_date DATE,
  discount_pct FLOAT64,     -- e.g. 0.30 = 30% off
  categories STRING,        -- ';'-separated category list, or 'All'
  promo_type STRING,        -- Sitewide | Category
  channel STRING
);

CREATE OR REPLACE TABLE `retail.stockouts` (
  week_start DATE,
  category STRING,
  region STRING,
  stockout_events INT64
);

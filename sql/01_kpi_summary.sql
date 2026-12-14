-- 01_kpi_summary.sql
-- KPI summary: total revenue, gross margin, margin %, sell-through rate,
-- promotional lift (headline, pooled), units sold, orders, AOV.
--
-- Expected results on the shipped data (2024-01-01 to 2024-12-29):
--   total_revenue      $1,901,202.74
--   gross_margin       $922,630.96  (48.5%)
--   sell_through_rate  82.8%  (27,693 of 33,442 units)
--   pooled_promo_lift  +48.6% units/day (unit-weighted mean across the 10 promos;
--                      see 05_promo_lift.sql for the per-promo calculation)
--   units_sold         27,693
--   orders             17,710 Complete orders
--   aov                $107.35
--   total_discount     $80,233.36 (4.0% of list price)
--   promo_revenue_share 14.5% ($276,339.61)
--   return_rate 8.0% | cancel_rate 3.9% | stockout_events 3,147
--
-- Definitions: revenue and margin count only order_items with
-- status = 'Complete'. Returned and cancelled items are excluded, and their
-- inventory goes back on the shelf (inventory_items.sold_at stays NULL).

-- Revenue, margin, orders, AOV, discounts (Complete items only)
SELECT
  SUM(sale_price) AS total_revenue,
  SUM(sale_price - p.cost) AS gross_margin,
  SAFE_DIVIDE(SUM(sale_price - p.cost), SUM(sale_price)) AS gross_margin_pct,
  COUNT(*) AS units_sold,
  COUNT(DISTINCT oi.order_id) AS orders,
  SAFE_DIVIDE(SUM(sale_price), COUNT(DISTINCT oi.order_id)) AS aov,
  SUM(discount_amount) AS total_discount,
  SAFE_DIVIDE(SUM(discount_amount), SUM(p.retail_price)) AS avg_discount_rate,
  SUM(CASE WHEN oi.promo_id IS NOT NULL THEN sale_price ELSE 0 END)
    AS promo_revenue,
  SAFE_DIVIDE(
    SUM(CASE WHEN oi.promo_id IS NOT NULL THEN sale_price ELSE 0 END),
    SUM(sale_price)) AS promo_revenue_share
FROM `retail.order_items` AS oi
JOIN `retail.products` AS p
  ON oi.product_id = p.id
WHERE oi.status = 'Complete';

-- Sell-through: units sold (sold_at set) / units received
SELECT
  COUNT(*) AS units_received,
  COUNTIF(sold_at IS NOT NULL) AS units_sold,
  SAFE_DIVIDE(COUNTIF(sold_at IS NOT NULL), COUNT(*)) AS sell_through_rate
FROM `retail.inventory_items`;

-- Order outcome rates and stockout events
SELECT
  SAFE_DIVIDE(COUNTIF(status = 'Returned'), COUNT(*)) AS return_rate,
  SAFE_DIVIDE(COUNTIF(status = 'Cancelled'), COUNT(*)) AS cancel_rate,
  COUNT(*) AS total_orders
FROM `retail.orders`;

SELECT SUM(stockout_events) AS stockout_events
FROM `retail.stockouts`;

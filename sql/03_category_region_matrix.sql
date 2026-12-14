-- 03_category_region_matrix.sql
-- Category × region matrix: revenue, margin, margin %, units, and
-- sell-through for every category × region cell, plus the category and
-- region rollups used by the dashboard.
--
-- Expected on the shipped data:
--   top category  Footwear, $425,469 (22.4% of revenue), 40.7% margin
--   top region    Southeast, $429,867 (22.6% of revenue), 48.6% margin
--   bottom region Southwest, $336,267 (17.7% of revenue)
--   highest-margin category Accessories, 61.0% on $67,382 revenue
--   lowest-margin category  Footwear, 40.7%
--
-- Region comes from the store that fulfilled the order (orders.store_id ->
-- stores.region). Inventory region comes from the distribution centre that
-- holds the unit (inventory_items.product_distribution_center_id ->
-- distribution_centers.region), so regional sell-through is a real measure:
-- each SKU's stock is split across the five regional DCs in proportion to
-- regional demand, and sales in a region draw down that region's stock.

-- Category × region cells
SELECT
  p.category,
  st.region,
  SUM(oi.sale_price) AS revenue,
  SUM(oi.sale_price - p.cost) AS gross_margin,
  SAFE_DIVIDE(SUM(oi.sale_price - p.cost), SUM(oi.sale_price)) AS margin_pct,
  COUNT(*) AS units
FROM `retail.order_items` AS oi
JOIN `retail.products` AS p
  ON oi.product_id = p.id
JOIN `retail.orders` AS o
  ON oi.order_id = o.order_id
JOIN `retail.stores` AS st
  ON o.store_id = st.id
WHERE oi.status = 'Complete'
GROUP BY p.category, st.region
ORDER BY revenue DESC;

-- Sell-through by category × region (inventory side)
SELECT
  ii.product_category AS category,
  dc.region,
  COUNT(*) AS units_received,
  COUNTIF(ii.sold_at IS NOT NULL) AS units_sold,
  SAFE_DIVIDE(COUNTIF(ii.sold_at IS NOT NULL), COUNT(*)) AS sell_through_rate
FROM `retail.inventory_items` AS ii
JOIN `retail.distribution_centers` AS dc
  ON ii.product_distribution_center_id = dc.id
GROUP BY category, region
ORDER BY category, region;

-- Category rollup
SELECT
  p.category,
  SUM(oi.sale_price) AS revenue,
  SAFE_DIVIDE(SUM(oi.sale_price),
              SUM(SUM(oi.sale_price)) OVER ()) AS revenue_share,
  SUM(oi.sale_price - p.cost) AS gross_margin,
  SAFE_DIVIDE(SUM(oi.sale_price - p.cost), SUM(oi.sale_price)) AS margin_pct,
  COUNT(*) AS units,
  AVG(oi.sale_price) AS avg_price
FROM `retail.order_items` AS oi
JOIN `retail.products` AS p
  ON oi.product_id = p.id
WHERE oi.status = 'Complete'
GROUP BY p.category
ORDER BY revenue DESC;

-- Region rollup
SELECT
  st.region,
  SUM(oi.sale_price) AS revenue,
  SAFE_DIVIDE(SUM(oi.sale_price),
              SUM(SUM(oi.sale_price)) OVER ()) AS revenue_share,
  SUM(oi.sale_price - p.cost) AS gross_margin,
  SAFE_DIVIDE(SUM(oi.sale_price - p.cost), SUM(oi.sale_price)) AS margin_pct,
  COUNT(*) AS units,
  COUNT(DISTINCT oi.order_id) AS orders,
  SAFE_DIVIDE(SUM(oi.sale_price), COUNT(DISTINCT oi.order_id)) AS aov
FROM `retail.order_items` AS oi
JOIN `retail.products` AS p
  ON oi.product_id = p.id
JOIN `retail.orders` AS o
  ON oi.order_id = o.order_id
JOIN `retail.stores` AS st
  ON o.store_id = st.id
WHERE oi.status = 'Complete'
GROUP BY st.region
ORDER BY revenue DESC;

-- Store rollup (region → store drill-down)
SELECT
  st.id AS store_id,
  st.name AS store_name,
  st.region,
  SUM(oi.sale_price) AS revenue,
  SUM(oi.sale_price - p.cost) AS gross_margin,
  SAFE_DIVIDE(SUM(oi.sale_price - p.cost), SUM(oi.sale_price)) AS margin_pct,
  COUNT(*) AS units,
  COUNT(DISTINCT oi.order_id) AS orders,
  SAFE_DIVIDE(SUM(oi.sale_price), COUNT(DISTINCT oi.order_id)) AS aov
FROM `retail.order_items` AS oi
JOIN `retail.products` AS p
  ON oi.product_id = p.id
JOIN `retail.orders` AS o
  ON oi.order_id = o.order_id
JOIN `retail.stores` AS st
  ON o.store_id = st.id
WHERE oi.status = 'Complete'
GROUP BY store_id, store_name, region
ORDER BY revenue DESC;

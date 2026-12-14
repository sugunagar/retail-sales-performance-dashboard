-- 04_top_bottom_skus.sql
-- Top and bottom SKUs by revenue, with units, margin %, and sell-through.
-- The same query drives the region → store → SKU drill-down when filtered
-- to one region or store (see the second query).
--
-- Expected on the shipped data:
--   top SKU    SKU-10099 Atlas Apparel Performance Footwear Pair,
--              $73,727, 583 units, 95.9% sell-through
--   #2         SKU-10097 UrbanThread Premium Footwear Pair,
--              $31,631, 251 units, 99.6% sell-through
--   bottom SKU SKU-10005 Marble & Main Heritage Accessory,
--              $441, 28 units, 87.5% sell-through
--   top 10 SKUs together: $295,829 (15.6% of total revenue) from 10 of 240 SKUs

-- SKU rollup (all regions, all stores)
WITH sku_sales AS (
  SELECT
    oi.product_id,
    p.sku,
    p.name,
    p.brand,
    p.category,
    SUM(oi.sale_price) AS revenue,
    SUM(oi.sale_price - p.cost) AS gross_margin,
    COUNT(*) AS units,
    AVG(oi.sale_price) AS avg_price
  FROM `retail.order_items` AS oi
  JOIN `retail.products` AS p
    ON oi.product_id = p.id
  WHERE oi.status = 'Complete'
  GROUP BY product_id, sku, name, brand, category
),
sku_inventory AS (
  SELECT
    product_id,
    COUNT(*) AS units_received,
    COUNTIF(sold_at IS NOT NULL) AS units_sold
  FROM `retail.inventory_items`
  GROUP BY product_id
)
SELECT
  s.sku,
  s.name,
  s.brand,
  s.category,
  s.revenue,
  s.gross_margin,
  SAFE_DIVIDE(s.gross_margin, s.revenue) AS margin_pct,
  s.units,
  s.avg_price,
  i.units_received,
  i.units_sold,
  SAFE_DIVIDE(i.units_sold, i.units_received) AS sell_through_rate
FROM sku_sales AS s
LEFT JOIN sku_inventory AS i
  ON s.product_id = i.product_id
ORDER BY s.revenue DESC;

-- Top 10 SKUs at one store (drill-down; change the store_id to explore)
-- Store 5 = Atlanta - Buckhead, the top store ($113,723).
SELECT
  p.sku,
  p.name,
  p.category,
  COUNT(*) AS units,
  SUM(oi.sale_price) AS revenue
FROM `retail.order_items` AS oi
JOIN `retail.products` AS p
  ON oi.product_id = p.id
JOIN `retail.orders` AS o
  ON oi.order_id = o.order_id
WHERE oi.status = 'Complete'
  AND o.store_id = 5
GROUP BY p.sku, p.name, p.category
ORDER BY revenue DESC
LIMIT 10;

-- 06_sell_through_diagnosis.sql
-- Sell-through diagnosis: is low sell-through a stock problem or a demand
-- problem? A category is a STOCK problem when demand beat supply (high
-- sell-through AND stockouts); a DEMAND problem when the demand was never
-- there (low sell-through, few stockouts).
--
-- Rules (identical to scripts/compute_metrics.py):
--   Stock problem   sell-through >= 80% AND stockout_events >= 20
--   Demand problem  sell-through < 70%
--   Balanced        otherwise
--
-- Expected on the shipped data:
--   Overall sell-through 82.8% (27,693 / 33,442 units), 3,147 stockout events
--   Stock problem (8): Footwear 88.3%/491, Outerwear 85.6%/424,
--     Pants 81.4%/240, Dresses 87.6%/416, Shirts 85.9%/409,
--     Activewear 83.3%/310, Hoodies & Sweatshirts 80.6%/230,
--     Accessories 87.1%/427
--   Demand problem (1): Swim 54.5%/38 — overbought against a short season
--   Balanced (1): Denim 78.8%/162
-- Verdict: a stock problem, not a demand problem — demand hit empty shelves
-- in 8 of 10 categories. Reallocate buys toward the high sell-through
-- categories and away from Swim before cutting elsewhere.

WITH inv_cat AS (
  SELECT
    product_category AS category,
    COUNT(*) AS units_received,
    COUNTIF(sold_at IS NOT NULL) AS units_sold
  FROM `retail.inventory_items`
  GROUP BY category
),
so_cat AS (
  SELECT category, SUM(stockout_events) AS stockout_events
  FROM `retail.stockouts`
  GROUP BY category
),
sales_cat AS (
  SELECT
    p.category,
    SUM(oi.sale_price) AS revenue,
    SUM(oi.sale_price - p.cost) AS gross_margin,
    COUNT(*) AS units
  FROM `retail.order_items` AS oi
  JOIN `retail.products` AS p
    ON oi.product_id = p.id
  WHERE oi.status = 'Complete'
  GROUP BY category
)
SELECT
  s.category,
  s.revenue,
  SAFE_DIVIDE(s.gross_margin, s.revenue) AS margin_pct,
  s.units AS units_sold,
  i.units_received,
  SAFE_DIVIDE(i.units_sold, i.units_received) AS sell_through_rate,
  COALESCE(so.stockout_events, 0) AS stockout_events,
  CASE
    WHEN SAFE_DIVIDE(i.units_sold, i.units_received) >= 0.80
         AND COALESCE(so.stockout_events, 0) >= 20
      THEN 'Stock problem — demand exceeded supply'
    WHEN SAFE_DIVIDE(i.units_sold, i.units_received) < 0.70
      THEN 'Demand problem — slow mover'
    ELSE 'Balanced'
  END AS diagnosis
FROM sales_cat AS s
JOIN inv_cat AS i
  ON s.category = i.category
LEFT JOIN so_cat AS so
  ON s.category = so.category
ORDER BY s.revenue DESC;

-- Where the stockouts happened: top week × category × region cells
SELECT week_start, category, region, stockout_events
FROM `retail.stockouts`
ORDER BY stockout_events DESC
LIMIT 20;

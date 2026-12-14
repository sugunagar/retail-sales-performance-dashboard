-- 02_weekly_trend.sql
-- Weekly revenue, margin, margin %, units, and orders, with the promotions
-- running in each week. Weeks start Monday. A 52-week spine keeps weeks
-- with no sales in the result (none are empty on the shipped data, but the
-- spine makes the query safe for other periods).
--
-- Expected on the shipped data:
--   peak week   2024-12-09, $65,474.38 (Holiday Sale)
--   trough week 2024-07-08, $27,963.64
--   weekly average revenue $36,561.59

WITH spine AS (
  SELECT week_start
  FROM UNNEST(
    GENERATE_DATE_ARRAY(DATE '2024-01-01', DATE '2024-12-23', INTERVAL 7 DAY)
  ) AS week_start
),
weekly AS (
  SELECT
    DATE_TRUNC(oi.created_at, WEEK(MONDAY)) AS week_start,
    SUM(oi.sale_price) AS revenue,
    SUM(oi.sale_price - p.cost) AS gross_margin,
    COUNT(*) AS units,
    COUNT(DISTINCT oi.order_id) AS orders
  FROM `retail.order_items` AS oi
  JOIN `retail.products` AS p
    ON oi.product_id = p.id
  WHERE oi.status = 'Complete'
  GROUP BY week_start
),
week_promos AS (
  SELECT
    s.week_start,
    STRING_AGG(pc.promo_name, '; ' ORDER BY pc.start_date) AS promos
  FROM spine AS s
  JOIN `retail.promo_calendar` AS pc
    ON pc.start_date <= DATE_ADD(s.week_start, INTERVAL 6 DAY)
   AND pc.end_date >= s.week_start
  GROUP BY s.week_start
)
SELECT
  s.week_start,
  COALESCE(w.revenue, 0) AS revenue,
  COALESCE(w.gross_margin, 0) AS gross_margin,
  SAFE_DIVIDE(COALESCE(w.gross_margin, 0), NULLIF(COALESCE(w.revenue, 0), 0))
    AS margin_pct,
  COALESCE(w.units, 0) AS units,
  COALESCE(w.orders, 0) AS orders,
  wp.promos
FROM spine AS s
LEFT JOIN weekly AS w
  ON s.week_start = w.week_start
LEFT JOIN week_promos AS wp
  ON s.week_start = wp.week_start
ORDER BY s.week_start;

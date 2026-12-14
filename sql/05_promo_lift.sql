-- 05_promo_lift.sql
-- Promotional lift per promotion, and the pooled headline lift.
--
-- Method (identical to scripts/compute_metrics.py): for each promo, compare
-- the in-scope categories' average daily units in the promo window with
-- their average daily units in the 14 days before + 14 days after the
-- window, excluding any baseline day that overlaps ANY promo for those
-- categories. Revenue lift is net of the discount; margin impact is
-- (promo daily margin $ − baseline daily margin $) × promo days.
--
-- Expected on the shipped data (units lift / revenue lift / margin impact /
-- discount given / verdict):
--   Winter Clearance        +56.6% / +24.4% / -$1,058 / $4,366  Volume up, margin down
--   Accessories Flash Sale  -3.3%  / -12.9% / -$125   / $106    Discounting without lift
--   Spring Active Event     +44.8% / +15.3% / -$274   / $1,778  Volume up, margin down
--   Memorial Day Sale       +27.8% / +3.4%  / -$2,230 / $5,013  Volume up, margin down
--   Summer Swim Event       +37.6% / +4.8%  / -$452   / $1,316  Volume up, margin down
--   Summer Clearance        +36.8% / -5.0%  / -$2,214 / $4,466  Ineffective — revenue fell
--   Back to School          +46.6% / +23.5% / -$164   / $5,297  Volume up, margin down
--   Fall Denim Days         +17.1% / -5.5%  / -$966   / $1,616  Ineffective — revenue fell
--   Black Friday Week       +64.3% / +15.7% / -$8,316 / $24,497 Volume up, margin down
--   Holiday Sale            +48.4% / +22.6% / -$4,670 / $31,777 Volume up, margin down
--   Pooled headline lift (unit-weighted mean): +48.6% units/day
--
-- Headline: not one of the 10 promotions grew margin dollars — every promo
-- bought units at the cost of margin. Two (Summer Clearance, Fall Denim
-- Days) lost revenue outright despite lifting units: discounts too deep
-- for the volume they bought. Lift for seasonal promos (Swim, Outerwear)
-- is directional — the adjacent-week baseline sits on a seasonal ramp.

WITH daily AS (
  -- Daily units / revenue / margin per category (Complete items only)
  SELECT
    oi.created_at AS day,
    p.category AS category,
    COUNT(*) AS units,
    SUM(oi.sale_price) AS revenue,
    SUM(oi.sale_price - p.cost) AS gross_margin
  FROM `retail.order_items` AS oi
  JOIN `retail.products` AS p
    ON oi.product_id = p.id
  WHERE oi.status = 'Complete'
  GROUP BY day, category
),
promo_cats AS (
  -- One row per (promo, in-scope category). 'All' expands to all 10 categories.
  SELECT
    pc.promo_id,
    pc.promo_name,
    pc.start_date,
    pc.end_date,
    pc.discount_pct,
    DATE_DIFF(pc.end_date, pc.start_date, DAY) + 1 AS promo_days,
    c.category
  FROM `retail.promo_calendar` AS pc
  CROSS JOIN (
    SELECT DISTINCT category FROM `retail.products`
  ) AS c
  WHERE pc.categories = 'All'
     OR c.category IN UNNEST(SPLIT(pc.categories, ';'))
),
-- Any day that is inside ANY promo for a category (used to clean baselines)
promo_days AS (
  SELECT DISTINCT category, day
  FROM promo_cats,
  UNNEST(GENERATE_DATE_ARRAY(start_date, end_date, INTERVAL 1 DAY)) AS day
),
promo_window AS (
  SELECT
    pc.promo_id,
    SUM(d.units) / MAX(pc.promo_days) AS units_per_day,
    SUM(d.revenue) / MAX(pc.promo_days) AS revenue_per_day,
    SUM(d.gross_margin) / MAX(pc.promo_days) AS margin_per_day,
    SUM(d.units) AS promo_units
  FROM promo_cats AS pc
  JOIN daily AS d
    ON d.category = pc.category
   AND d.day BETWEEN pc.start_date AND pc.end_date
  GROUP BY pc.promo_id
),
baseline_days AS (
  -- Calendar days in the 14-before/14-after window, clipped to the data
  -- range, excluding days that overlap ANY promo for the promo's categories.
  -- The denominator is calendar days (a category can have a zero-sale day),
  -- matching scripts/compute_metrics.py.
  SELECT DISTINCT pc.promo_id, d AS day
  FROM (SELECT DISTINCT promo_id, start_date, end_date FROM promo_cats) AS pc,
  UNNEST(GENERATE_DATE_ARRAY(DATE_SUB(pc.start_date, INTERVAL 14 DAY),
                             DATE_ADD(pc.end_date, INTERVAL 14 DAY),
                             INTERVAL 1 DAY)) AS d
  WHERE (d BETWEEN DATE_SUB(pc.start_date, INTERVAL 14 DAY)
               AND DATE_SUB(pc.start_date, INTERVAL 1 DAY)
      OR d BETWEEN DATE_ADD(pc.end_date, INTERVAL 1 DAY)
               AND DATE_ADD(pc.end_date, INTERVAL 14 DAY))
    AND d BETWEEN DATE '2024-01-01' AND DATE '2024-12-29'
    AND NOT EXISTS (
      SELECT 1
      FROM promo_days AS pd
      JOIN promo_cats AS pc2
        ON pc2.category = pd.category
       AND pc2.promo_id = pc.promo_id
      WHERE pd.day = d
    )
),
baseline_window AS (
  SELECT
    bd.promo_id,
    SUM(COALESCE(d.units, 0)) / COUNT(DISTINCT bd.day) AS units_per_day,
    SUM(COALESCE(d.revenue, 0)) / COUNT(DISTINCT bd.day) AS revenue_per_day,
    SUM(COALESCE(d.gross_margin, 0)) / COUNT(DISTINCT bd.day)
      AS margin_per_day
  FROM baseline_days AS bd
  JOIN promo_cats AS pc
    ON pc.promo_id = bd.promo_id
  LEFT JOIN daily AS d
    ON d.category = pc.category
   AND d.day = bd.day
  GROUP BY bd.promo_id
),
discounts AS (
  SELECT promo_id, SUM(discount_amount) AS discount_given
  FROM `retail.order_items`
  WHERE status = 'Complete' AND promo_id IS NOT NULL
  GROUP BY promo_id
),
per_promo AS (
  SELECT
    pc.promo_id,
    pc.promo_name,
    pc.start_date,
    pc.end_date,
    pc.discount_pct,
    pc.promo_days,
    SAFE_DIVIDE(pw.units_per_day - bw.units_per_day, bw.units_per_day)
      AS units_lift_pct,
    SAFE_DIVIDE(pw.revenue_per_day - bw.revenue_per_day, bw.revenue_per_day)
      AS revenue_lift_pct,
    (pw.margin_per_day - bw.margin_per_day) * pc.promo_days AS margin_delta,
    COALESCE(d.discount_given, 0) AS discount_given,
    pw.units_per_day AS promo_units_per_day,
    bw.units_per_day AS baseline_units_per_day,
    pw.promo_units
  FROM (SELECT DISTINCT promo_id, promo_name, start_date, end_date,
               discount_pct, promo_days FROM promo_cats) AS pc
  JOIN promo_window AS pw USING (promo_id)
  JOIN baseline_window AS bw USING (promo_id)
  LEFT JOIN discounts AS d USING (promo_id)
)
SELECT
  promo_id,
  promo_name,
  start_date,
  end_date,
  discount_pct,
  promo_days,
  units_lift_pct,
  revenue_lift_pct,
  margin_delta,
  discount_given,
  promo_units_per_day,
  baseline_units_per_day,
  CASE
    WHEN units_lift_pct < 0.05 THEN 'Discounting without lift'
    WHEN revenue_lift_pct > 0 AND margin_delta > 0
      THEN 'Effective — volume and margin up'
    WHEN revenue_lift_pct > 0 THEN 'Volume up, margin down'
    ELSE 'Ineffective — revenue fell'
  END AS verdict
FROM per_promo
ORDER BY start_date;

-- Pooled headline lift: unit-weighted mean of per-promo unit lifts.
-- (Run the per-promo query above into a temp table, or re-run the CTEs with
-- this final SELECT instead — the CTE block is identical.)
--   SELECT SUM(units_lift_pct * promo_units) / SUM(promo_units)
--     AS pooled_units_lift_pct
--   FROM per_promo;
-- Expected: +48.6%.

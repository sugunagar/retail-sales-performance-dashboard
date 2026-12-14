# SQL — BigQuery

BigQuery Standard SQL for every metric in the dashboard. The Python
implementation of the same logic is `scripts/compute_metrics.py`; the two
agree on the shipped data (expected results are listed at the top of each
file).

## Setup

1. Create a dataset (these queries use `retail`):
   `bq mk --dataset your-project:retail`
2. Run `00_create_tables.sql` to create the empty tables.
3. Load the CSVs from `data/` into the matching tables, e.g.:
   ```
   bq load --source_format=CSV --skip_leading_rows=1 \
     your-project:retail.orders data/orders.csv
   ```
   or in the console: Create table → Upload → CSV, autodetect schema,
   skip 1 header row. Repeat for `order_items`, `products`, `inventory_items`, `distribution_centers`, `stores`, `promo_calendar`,
   `stockouts`.
4. Run the numbered queries in order. They are read-only (`SELECT`, except
   the DDL in `00_create_tables.sql`).

## Files

| File | What it computes |
| --- | --- |
| `00_create_tables.sql` | Dataset + table DDL for the 8 included source tables |
| `01_kpi_summary.sql` | KPI summary: revenue, margin, margin %, sell-through, units, orders, AOV, discounts, promo share, return/cancel rates, stockouts |
| `02_weekly_trend.sql` | Weekly revenue / margin / units / orders with promotions per week |
| `03_category_region_matrix.sql` | Category × region matrix, category rollup, region rollup, store rollup |
| `04_top_bottom_skus.sql` | Top/bottom SKUs by revenue; top-10 SKUs at one store (drill-down) |
| `05_promo_lift.sql` | Promotional lift per promo + pooled headline lift |
| `06_sell_through_diagnosis.sql` | Sell-through diagnosis: stock problem vs demand problem, by category |

## Tableau

The published workbook uses `data/retail-tableau-redesign-data.xlsx`, with each sheet kept at its own grain. See `tableau/retail-tableau-redesign-build-spec.md`. The customer identity table is intentionally omitted and is not needed by these queries.

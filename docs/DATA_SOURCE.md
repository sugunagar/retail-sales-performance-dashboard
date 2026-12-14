# Data source

## What this data is

**Synthetic sample data, generated to match the schema of Google's public
`thelook_ecommerce` dataset** (`bigquery-public-data.thelook_ecommerce`).
It is **not** the real thelook_ecommerce sample — this environment has no
BigQuery access and no authenticated Kaggle download, so the data was
generated locally with a fixed random seed (seed 42) to match that schema's
grain and fields, with realistic seasonality, category economics, and
promotional effects. Every number in this repo is computed from these files,
so the analysis is real analysis of this dataset; the dataset itself is
labelled synthetic wherever it appears.

Metrics logic: `scripts/compute_metrics.py` and the BigQuery queries in `sql/`.

## Coverage

- **Period:** 52 weeks, 2024-01-01 to 2024-12-29
- **Orders:** 20,113 (17,710 Complete, 1,611 Returned, 792 Cancelled)
- **Order items:** 31,469 (27,693 Complete, 2,512 Returned, 1,264 Cancelled)
- **Products:** 240 SKUs across 10 categories, 12 brands
- **Inventory:** 33,442 units received; 27,693 sold (sell-through 82.8%)
- **Stores:** 20 stores in 5 regions, served by 5 distribution centres
- **Customers:** 3,000 synthetic customer IDs appear in orders; the customer identity table is intentionally omitted from this repository
  emails use the `example.com` domain)
- **Promotions:** 10, from Winter Clearance (Jan) to Holiday Sale (Dec)

## Tables

| File | Rows | Grain | Notes |
| --- | --- | --- | --- |
| `orders.csv` | 20,113 | One row per order | thelook_ecommerce `orders`, plus `store_id` (extension) |
| `order_items.csv` | 31,469 | One row per item in an order | thelook_ecommerce `order_items`, plus `discount_amount` and `promo_id` (extensions) |
| `products.csv` | 240 | One row per SKU | thelook_ecommerce `products` |
| `inventory_items.csv` | 33,442 | One row per physical unit received | thelook_ecommerce `inventory_items`; `sold_at` is set only for units sold in a Complete order |
| `distribution_centers.csv` | 5 | One row per distribution centre | thelook_ecommerce `distribution_centers`, plus `region` (extension) |
| `stores.csv` | 20 | One row per store | **Extension** — not in thelook_ecommerce; enables the region → store → SKU drill-down |
| `promo_calendar.csv` | 10 | One row per promotion | **Extension** — not in thelook_ecommerce; the promotional calendar blended into the dashboard |
| `stockouts.csv` | 599 | One row per week × category × region with ≥1 stockout | **Extension** — recorded at generation time when demand picked an SKU with no inventory left at that region's distribution centre |

`data/retail-tableau-redesign-data.xlsx` contains the Tableau-ready aggregates at their final grains. Different grains must not be row-joined.

## Design choices that shape the story

- **Category economics differ:** Accessories is low-ticket, high-margin
  (61.0%); Footwear is high-ticket, lower-margin (40.7%). So revenue and
  margin leaders are different categories.
- **Seasonality is real:** Swim peaks in summer, Outerwear in winter,
  Back-to-School lifts Footwear and Denim in August, and Q4 lifts everything.
- **Promotions differ in strength:** most lift volume; the Accessories Flash
  Sale barely moves it (−3.3% units/day) and Fall Denim Days is mediocre
  (+17.1%). The promo analysis therefore has real winners and losers.
- **Inventory is finite per SKU per region.** When demand picks an
  out-of-stock SKU it is recorded as a stockout event, so sell-through can
  be diagnosed as a stock problem vs a demand problem.
- **Swim is deliberately overbought:** stock sized on the annual average
  against a short summer season, so it ends the year as the demand-problem
  category (54.5% sell-through, only 38 stockout events).
- **Returns and cancellations:** ~8% of orders are returned, ~4% cancelled.
  Revenue and margin count only Complete order items; returned and cancelled
  items go back on the shelf (`inventory_items.sold_at` stays NULL).

## Privacy

No real personal data. The customer identity table is omitted; orders contain synthetic customer IDs only, with no names, email addresses, street addresses, or phone numbers.
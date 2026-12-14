# Data dictionary

All tables live in `data/`. Dates are ISO `YYYY-MM-DD`. Money is USD.
Synthetic sample data generated to match the `thelook_ecommerce` schema —
see `DATA_SOURCE.md`.

## orders.csv — 20,113 rows, one per order

| Column | Type | Description |
| --- | --- | --- |
| order_id | int | Order key (100001+) |
| user_id | int | Synthetic customer ID (identity table omitted) |
| status | string | `Complete` (17,710) / `Returned` (1,611) / `Cancelled` (792) |
| gender | string | Customer gender as recorded on the order, `F` / `M` |
| created_at | date | Order date, 2024-01-01 to 2024-12-29 |
| returned_at | date | Null unless status = `Returned` |
| shipped_at | date | Null for Cancelled orders |
| delivered_at | date | Null for Cancelled orders |
| num_of_item | int | Items in the order (1–3) |
| store_id | int | Fulfilling store → `stores.id` (extension — not in thelook_ecommerce) |

## order_items.csv — 31,469 rows, one per item in an order

| Column | Type | Description |
| --- | --- | --- |
| id | int | Order-item key |
| order_id | int | → `orders.order_id` |
| user_id | int | Synthetic customer ID (identity table omitted) |
| product_id | int | → `products.id` |
| inventory_item_id | int | Physical unit sold → `inventory_items.id`; NULL for Returned/Cancelled items (the unit went back on the shelf) |
| status | string | Mirrors the order status: `Complete` (27,693) / `Returned` (2,512) / `Cancelled` (1,264) |
| created_at | date | Sale date |
| shipped_at / delivered_at / returned_at | date | Fulfilment dates (nulls as in orders) |
| sale_price | decimal | Net price actually paid (list price minus discount) |
| discount_amount | decimal | Discount given on this item (extension); 0 when no promo applied |
| promo_id | string | Promo active for this item's category on this date, e.g. `P009` (extension); NULL when no promo applied |

## products.csv — 240 rows, one per SKU

| Column | Type | Description |
| --- | --- | --- |
| id | int | Product key |
| cost | decimal | Unit cost to the retailer |
| category | string | One of 10 categories (24 SKUs each): Accessories, Activewear, Denim, Dresses, Footwear, Hoodies & Sweatshirts, Outerwear, Pants, Shirts, Swim |
| name | string | Product name, e.g. `Atlas Apparel Performance Footwear Pair` |
| brand | string | One of 12 brands |
| retail_price | decimal | List price (before discount) |
| department | string | Accessories / Men / Women / Unisex |
| sku | string | `SKU-10001` to `SKU-10240` |
| distribution_center_id | int | Home DC → `distribution_centers.id` (note: inventory is split across all five DCs per SKU — see `inventory_items`) |

## inventory_items.csv — 33,442 rows, one per physical unit received

| Column | Type | Description |
| --- | --- | --- |
| id | int | Inventory-item key |
| product_id | int | → `products.id` |
| created_at | date | Received date (Dec 2023) |
| sold_at | date | Sale date; NULL until the unit is sold in a Complete order (27,693 set, 5,749 NULL) |
| cost | decimal | Unit cost (copied from the product) |
| product_category / product_name / product_brand / product_retail_price / product_department / product_sku | — | Product attributes denormalised onto the unit (thelook_ecommerce pattern) |
| product_distribution_center_id | int | DC holding this unit → `distribution_centers.id`. Each SKU's stock is split across the five DCs in proportion to regional demand, so regional sell-through is a real measure. |

## distribution_centers.csv — 5 rows

| Column | Type | Description |
| --- | --- | --- |
| id | int | DC key |
| name | string | Allentown PA, Memphis TN, Columbus OH, Dallas TX, Reno NV |
| latitude / longitude | float | DC coordinates |
| region | string | Northeast / Southeast / Midwest / Southwest / West (extension) |

## stores.csv — 20 rows (extension — not in thelook_ecommerce)

| Column | Type | Description |
| --- | --- | --- |
| id | int | Store key |
| name | string | e.g. `Atlanta - Buckhead` |
| region | string | One of 5 regions (4 stores each) |
| distribution_center_id | int | Serving DC → `distribution_centers.id` |
| city / state | string | Store city and state |

## promo_calendar.csv — 10 rows (extension — not in thelook_ecommerce)

| Column | Type | Description |
| --- | --- | --- |
| promo_id | string | `P001`–`P010` |
| promo_name | string | e.g. `Black Friday Week` |
| start_date / end_date | date | Promo window (inclusive) |
| discount_pct | float | e.g. `0.30` = 30% off |
| categories | string | `;`-separated category list, or `All` for sitewide |
| promo_type | string | `Sitewide` / `Category` |
| channel | string | `All channels` |

## stockouts.csv — 599 rows (extension — not in thelook_ecommerce)

| Column | Type | Description |
| --- | --- | --- |
| week_start | date | Monday of the week |
| category | string | Category |
| region | string | Region |
| stockout_events | int | Times demand picked an SKU with no inventory left at that region's DC that week (3,147 total). Only week × category × region cells with ≥1 event appear. |

## Metric definitions

| Metric | Definition |
| --- | --- |
| Revenue | `SUM(sale_price)` over order_items with status = `Complete` |
| Gross margin | `SUM(sale_price − cost)` over the same items (cost from `products`) |
| Gross margin % | Gross margin ÷ revenue |
| Sell-through rate | `inventory_items` with `sold_at` set ÷ all inventory units |
| Promotional lift | Per promo: in-scope categories' average daily units in the promo window vs their average daily units in the 14 days before + 14 days after, excluding days overlapping any other promo. Headline = unit-weighted mean across all 10 promos. |
| Revenue lift | Same comparison on net revenue (after discount) |
| Margin impact | (Promo daily margin $ − baseline daily margin $) × promo days |
| AOV | Revenue ÷ distinct Complete orders |
| Stockout events | Recorded at generation time (see `stockouts.csv`) |
| Diagnosis | Stock problem: sell-through ≥ 80% and ≥ 20 stockouts. Demand problem: sell-through < 70%. Else Balanced. |

## Tableau workbook data

`data/retail-tableau-redesign-data.xlsx` contains the final Tableau-ready sheets: `kpis`, `weekly`, `region`, `category`, `category_region`, `store_map`, `sku_detail`, `sku_boxplot`, `promo_lift`, `order_status`, `returns_by_region`, `stockouts`, `stockouts_weekly`, and `README_definitions`. Percent fields ending `_pct` are already in percent units.

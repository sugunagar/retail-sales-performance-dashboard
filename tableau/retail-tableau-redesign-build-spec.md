# Retail Tableau Dashboard — Redesign Build Spec

Tableau Web Authoring. Synthetic 2024 apparel retail data: 20 stores, 5 regions, 10 categories, 240 SKUs. Revenue and margin are Complete orders only.

Published workbook: https://public.tableau.com/app/profile/suguna.g3573/viz/RetailSalesPerformance2024/1ExecutiveKPI

## Design rules

- Dashboard size: **1600 × 900** fixed, every page. White cards on the apparel-retail background theme below. No sidebar, no dark healthcare look.
- **Background theme:** same on all 5 pages — soft blue-to-mint gradient (`#B7D1FF` → `#C9E6F2` → `#AEDFCB`) matching the blue/teal charts, subtle fabric-weave texture, white stitched dashed frame, blue-to-teal top rail with a small orange end accent, faint storefront arches in the outer corners, and fine line-art clothing rail / hangers / shirt / small price tag in the empty header centre. Motifs stay in margins/header only; chart cards remain opaque white with soft shadows, so nothing sits behind chart text. Not beige, rainbow, dark navy, clip-art, or a literal mall.
- Tableau asset: `retail-tableau-background-theme.png`, exactly **1600 × 900**. Add it first on each dashboard as a floating Image object at **x 0, y 0, w 1600, h 900**, send to back, then place the white worksheet/KPI/filter objects above it with the preview margins/gaps. Keep worksheet/dashboard object backgrounds white where they are cards; do not make chart plotting areas transparent over the weave.
- **Title-only compact header on every page** (page number, title, “2024 · Synthetic data”, filter chips). No masthead, no large written-info box, no paragraphs.
- KPI cards across the top, familiar charts, detail table underneath, synthetic-data footer.
- **Exactly ONE bar-chart panel across the entire 5-page dashboard:** Page 2, Revenue by category, sorted descending, **every bar the same blue `#2563EB`** (no highlight bar). No other bar/column charts and no bar-like substitutes (no lollipop ranking, Pareto bars, waterfall bars, bullet bars, horizontal ranked bars).
- **No rainbow bars or rainbow categorical palette elsewhere.** The one colourful exception is the geographic map: location-pin symbols coloured by the 5 regions, with a legend.
- **Maximum one table/grid-like panel per page.** Each page keeps one compact detail table; heatmap grids were removed so no page shows two tables/grids.

### Palette

| Meaning | Hex |
|---|---|
| Page theme / card | blue-to-mint `#B7D1FF` → `#C9E6F2` → `#AEDFCB` / `#FFFFFF`; solid fallback `#C9E6F2` |
| Primary blue (revenue, the single bar chart, lines) | `#2563EB` |
| Light blue (donut second shade) | `#5B8DEF` |
| Teal/green (margin, sell-through, positive promo) | `#0F766E`, `#2A9D8F` |
| Orange accent (promotions, peak/markers) | `#E86A10` |
| Coral/red (risk/negative only: returns, stockouts, slow, negative margin) | `#D64545` |
| Grays | `#64748B`, `#94A3B8`, `#CBD5E1`, grid `#E3E9F2` |

Donut shades only: `#2563EB`, `#5B8DEF`, `#2A9D8F`, `#94A3B8`, `#CBD5E1`. Category treemap is a restrained blue-to-teal sequence. **Map pins only:** West `#2563EB`, Southwest `#F59E0B`, Midwest `#0F9D8A`, Southeast `#E5484D`, Northeast `#7C3AED`, white pin centre/stroke and matching legend.

## Definitions and truth limits

- Revenue/margin: Complete orders only. Margin % = margin ÷ revenue (weighted).
- Orders: Complete. AOV = revenue ÷ Complete orders. Units: Complete-order items.
- Sell-through % = units sold ÷ units received (weighted). Do not claim inventory turnover.
- Return rate (order KPI) = 1,611 / (17,710 + 1,611) = **8.3%**, cancellations excluded. Category/SKU return fields are item-level if used.
- Stockouts are events, never lost-sales dollars. Chain median/averages are data-derived, not targets.
- Weighted ratios only. Unit lift ≠ revenue lift. No summed causal margin total.
- Not in data — do not show: targets/plan, prior year, footfall, supplier/lead time, staff, sales/sq ft, lost-sales dollars, GMROI, weeks cover, channel, customer segments, turnover.

Promotion caveat (Page 5 tiny footer + tooltips): Baseline is 14 days before + 14 days after each promotion, excluding overlapping in-scope promo days and days outside the data. Cannibalisation / pull-forward not measured; not proven causal incrementality.

## Data source

`../data/retail-tableau-redesign-data.xlsx`: `kpis`, `weekly`, `region`, `category`, `category_region`, `store_map`, `sku_detail`, `sku_boxplot`, `promo_lift`, `order_status`, `returns_by_region`, `stockouts`, `stockouts_weekly`, `README_definitions`. `stockouts_weekly` is the only added aggregate: all 52 weeks summed from `stockouts`, including explicit zero-event weeks, total 3,147. Connect sheets as separate sources/relate only for filter actions; different grains must not be row-joined. `*_pct` fields are already percent units (e.g. 48.5) — do not apply % formatting twice. Map: use supplied latitude/longitude.

Calculated fields only if needed: weighted `SUM([margin])/SUM([revenue])`; dumbbell `Baseline index = 100`, `Promo index = 100 + [units_lift_pct]`.

## Pages and chart inventory

### 1. Executive KPI
KPI cards: Revenue $1,901,203, Gross margin 48.5%, Orders 17,710, AOV $107.35, Sell-through 82.8%, Return rate 8.3%.
- **Line/area:** `weekly.week_start` × `revenue` (blue), `rolling_4w` dashed teal, average-week $36,562 reference, peak 9 Dec $65,474 marker.
- **Donut:** `region.revenue` share, restrained blue/teal/gray shades above, labels with share + $.
- **Treemap:** `category`, area = `revenue`, labels = category + $k + `revenue_share_pct`, restrained blue-to-teal sequence (not rainbow).
- **Table:** region, revenue, share, margin %, orders, AOV, sell-through, returns + chain total. Donut click filters page where practical; visible Region filter fallback.

### 2. Sales & Categories
KPI cards: 10 categories, Footwear $425,469 (22.4%), best margin 61.0% Accessories, top 10 SKUs 15.6%, 126 SKUs to 80%.
- **THE ONLY BAR CHART:** `category.revenue` sorted descending, horizontal, **all 10 bars `#2563EB`**, $ labels. Category filter action to SKU table.
- **Bubble:** category `revenue` × `margin_pct`, size `units`, all teal, chain 48.5% dashed line, selective labels + tooltips.
- **Line only:** `sku_detail.revenue_rank` × `cum_revenue_share_pct`, markers Top 10 15.6% and 126 to 80%. No Pareto bars.
- **Table:** SKU detail (240, preview top 8), SKU/category/revenue/margin %/units/sell-through, category filter, revenue descending.

### 3. Store Performance
KPI cards: 20 stores, median $94,807, Atlanta $113,723, Denver $79,186, margin spread 0.9 pts.
- **Geographic pin map:** `store_map` latitude/longitude, **all 20 stores as location-pin symbols**, pin colour = `region` (West blue `#2563EB`, Southwest amber `#F59E0B`, Midwest teal `#0F9D8A`, Southeast coral `#E5484D`, Northeast purple `#7C3AED`), pin size = `revenue`, matching pin legend, selective readable city labels, full store/city/state/revenue in tooltips/table. Click filters table. (Preview map is inline SVG state geometry so it renders in the PDF, not an external image.)
- **Scatter:** store `revenue` × `margin_pct`, blue, narrow axis labelled.
- **Bubble:** `orders` × `aov`, size `revenue`, teal.
- **Table:** all 20 stores (preview top 7), store/region/revenue/margin %/orders/AOV/returns, region filter.

### 4. Inventory
KPI cards: sell-through 82.8%, 5,749 left, 3,147 stockout events, 39 slow SKUs, Swim 54.5%.
- **Box plot:** `sku_boxplot`, category × SKU `sell_through_pct`, blue boxes/teal points, 70% slow line.
- **Line/area:** `stockouts_weekly.week_start` × `stockout_events`, red, all 52 weeks including zeros, peak 626 in week of 23 Dec, total 3,147 events.
- **Scatter/bubble:** category `sell_through_pct` × `stockouts`, size `units_remaining`, blue with red only below 70%.
- **Table:** slowest SKUs under 70% (39), SKU/category/sell-through/received/sold/left/revenue, category filter.

### 5. Promotions & Margin
KPI cards: 10 promos, discounts $80,233, pooled unit lift +48.6%, median +41.2%, 0 of 10 margin-positive.
- **Dumbbell:** baseline index 100 (open gray) vs promo index `100+units_lift_pct` (teal, red if negative), thin connector, unit-lift labels. Units/day indexed so sitewide and category promos share a scale.
- **Bubble:** `discount_pct` × `units_lift_pct`, size `discount_given`, orange (red if negative).
- **Scatter:** `units_lift_pct` × `margin_impact`, red, per promo not summed.
- **Table:** all 10, promotion/discount/unit lift/revenue lift (separate)/margin impact/discounts. Caveat footer.

## QA numbers

Revenue $1,901,203; margin $922,631 = 48.5%; orders 17,710; AOV $107.35; units 27,693; discounts $80,233; received 33,442, remaining 5,749, sell-through 82.8%; stockouts 3,147; return rate 8.3%; peak week 2024-12-09 $65,474, average $36,562; store median $94,807, Atlanta $113,723, Denver $79,186; top 10 SKUs 15.6%, 126 to 80%, 39 under 70%; pooled unit lift +48.6%, median +41.2%, 0 of 10 margin-positive. Grains: 5/10/20/240/10. Region/category/store/weekly revenue each reconcile to total.

**Bar/table audit:** 1 bar panel total (Page 2), 10 bars, all `#2563EB`; exactly 1 table/grid-like panel on every page; 20 store pins. Theme pass changed CSS/background only — preview body, charts, layout and numbers are identical to the pre-theme version. Panel types: line, donut, treemap, table / bar, bubble, line, table / pin map, scatter, bubble, table / box plot, line, scatter, table / dumbbell, bubble, scatter, table.

## Tableau feasibility limits (honest)

- KPI cards are individual worksheets; exact spacing/shadows/fonts will differ slightly in Web Authoring.
- Background limit: Tableau has no true CSS-style dashboard background image. The PNG must be a floating Image object sent to back, which usually means building the page with floating objects/containers above it; a purely tiled layout can cover it, reserve space for it, or make exact 1600 × 900 alignment fiddly in Tableau Public Web Authoring. If the web session cannot position/send it back cleanly, use the solid fallback dashboard colour **`#C9E6F2`** with white cards (gradient/weave/motifs will be lost), rather than stretching the PNG or letting motifs sit under chart text. Fixed 1600 × 900 sizing is required or the image and objects will drift apart.
- Donut needs a dual-axis pie build; treemap rectangle order/labels are Tableau-controlled and may differ; box plot is a reference distribution with limited jitter; dumbbell needs Measure Values/dual axis with the two index calculations and may need manual connector formatting.
- Cumulative line uses precomputed rank/share, so it will not recompute correctly under category filtering — keep it chain-level or exclude it from filter actions.
- Map base style/labels are Tableau's; use supplied lat/long, Shape marks, colour = region, size = revenue. Honest pin limit: the exact teardrop pin with white centre may need a custom shape image/palette prepared outside Tableau Public Web Authoring; if custom shapes are unavailable in the web session, use Tableau's closest built-in marker shape and keep the same 5 region colours/legend — do not revert to plain blue dots. Pin size ranges and label placement will differ slightly. Selective scatter labels may need manual label selection; full identity stays in tooltips/tables.
- Tables scroll (preview shows top rows). Cross-source filter actions need matching field names; keep visible filters as fallback. Set colours manually so no view reverts to Tableau's default categorical palette.

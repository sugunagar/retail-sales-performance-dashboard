<div align="center">

# 👗 Retail Sales Performance 2024
### 🛍️ Apparel Trading · 🏬 Store Performance · 📦 Inventory · 🏷️ Promotions & Margin

![Tableau](https://img.shields.io/badge/Tableau-Public-E97627?style=for-the-badge&logo=tableau&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-BigQuery-2563EB?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-Metrics-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pages](https://img.shields.io/badge/5-Dashboards-0F766E?style=for-the-badge)
![Data](https://img.shields.io/badge/Data-Synthetic-A855F7?style=for-the-badge)

### 🚀 [OPEN THE LIVE TABLEAU DASHBOARD](https://public.tableau.com/app/profile/suguna.g3573/viz/RetailSalesPerformance2024/1ExecutiveKPI)

**20 stores · 5 regions · 10 categories · 240 SKUs · 52 weeks**

</div>

---

## ✨ Dashboard at a glance

| 💰 Revenue | 📈 Gross margin | 🧾 Orders | 🛒 AOV | 👕 Sell-through | ↩️ Returns |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **$1,901,203** | **48.5%** | **17,710** | **$107.35** | **82.8%** | **8.3%** |

> [!TIP]
> **The story in one line:** Footwear drives **22.4% of revenue**, but Accessories earns the best margin at **61.0%** — while **0 of 10 promotions** were margin-positive.

A five-page Tableau portfolio dashboard analysing a synthetic 2024 apparel retailer: trading performance, categories, stores, inventory risk, and whether promotions actually paid.

> [!IMPORTANT]
> **Synthetic data only.** The dataset was generated to match the schema of Google's public `thelook_ecommerce` sample; it is not real retailer or customer data. Revenue and margin count **Complete orders only**. The customer identity table is intentionally omitted.

> [!NOTE]
> Images below are the **approved design preview**, not screenshots of the published Tableau workbook. Tableau Web Authoring controls some spacing, labels, markers, and chart rendering, so the live workbook may differ slightly.

## 📊 Verified headline numbers

| Measure | Result |
|---|---:|
| Revenue | $1,901,203 |
| Gross margin | $922,631 · 48.5% |
| Complete orders / units | 17,710 / 27,693 |
| Average order value | $107.35 |
| Peak revenue week | Week of 9 Dec 2024 · $65,474 |
| Average week | $36,562 |
| Footwear revenue | $425,469 · 22.4% |
| Best category margin | Accessories · 61.0% |
| Store revenue median | $94,807 |
| Sell-through | 82.8% · 5,749 units remaining |
| Stockout events | 3,147 |
| Slow SKUs under 70% sell-through | 39 |
| Discounts given | $80,233 |
| Promotion unit lift | +48.6% pooled · +41.2% median |
| Margin-positive promotions | 0 of 10 |

## 🖥️ Explore the five pages

### 1️⃣ 📈 Executive KPI
Weekly revenue with a four-week rolling view, regional share, category treemap, and one regional detail table.

![Executive KPI — approved design preview](screenshots/01-executive-kpi-approved-preview.jpg)

### 2️⃣ 👟 Sales & Categories
The dashboard's **only bar chart** — all ten category bars in one blue — plus margin bubbles, cumulative SKU revenue, and SKU detail. The top 10 SKUs contribute 15.6%; it takes 126 SKUs to reach 80%.

![Sales and Categories — approved design preview](screenshots/02-sales-categories-approved-preview.jpg)

### 3️⃣ 🗺️ Store Performance
A colourful geographic store map by region, revenue-versus-margin scatter, orders-versus-AOV bubbles, and store detail. Store revenue ranges from Denver at $79,186 to Atlanta at $113,723 in the design data.

![Store Performance — approved design preview](screenshots/03-store-performance-approved-preview.jpg)

### 4️⃣ 📦 Inventory
Category sell-through distributions, all 52 weeks of stockout events, inventory risk, and the slowest SKUs. Swim ends at 54.5% sell-through; stockouts peak at 626 events in the week of 23 Dec.

![Inventory — approved design preview](screenshots/04-inventory-approved-preview.jpg)

### 5️⃣ 🏷️ Promotions & Margin
Baseline-versus-promotion unit performance, discount depth, margin impact, and all ten promotions in one table. Volume rose, but none of the ten promotions was margin-positive.

![Promotions and Margin — approved design preview](screenshots/05-promotions-margin-approved-preview.jpg)

## 🎨 Design choices

- Blue-to-mint fabric-inspired apparel theme with clean white cards
- Compact title-only headers — no large text boxes wasting dashboard space
- **Exactly one bar chart across all five pages**, with every bar in one colour
- Colourful geographic map markers by region
- **One detail table per page**
- Familiar KPI cards and charts first, diagnostics and detail underneath

## 🛠️ Techniques

- Tableau Public dashboards, calculated fields, maps, treemaps, box plots, bubbles, and detail tables
- Python metric computation from source CSVs
- BigQuery Standard SQL for KPIs, weekly trends, category/region rollups, SKUs, promotion lift, and sell-through diagnosis
- Weighted ratios, reconciled grains, and separate Tableau sheets to avoid row-joining unlike grains

## ⚠️ Honest caveats

- Promotion baseline is 14 days before plus 14 days after each promotion, excluding overlapping in-scope promotion days and days outside the data. Cannibalisation and pull-forward are not measured, so lift is **not proven causal incrementality**.
- Unit lift is not revenue lift, and promotion margin impacts are not summed into a causal total.
- Stockouts are events, not lost-sales dollars.
- Sell-through is units sold divided by units received; it is not inventory turnover.
- The data contains no targets, prior year, footfall, supplier lead times, staffing, channel performance, GMROI, or weeks of cover, so none are invented.

## 📂 Repository structure

```text
data/          Synthetic source CSVs + Tableau-ready workbook data
docs/          Data source and data dictionary
scripts/       Python metric computation
sql/           BigQuery setup and analysis queries
tableau/       Background theme and final build specification
screenshots/   Approved design preview pages
README.md
```

Start with [the data source](docs/DATA_SOURCE.md), [data dictionary](docs/DATA_DICTIONARY.md), [SQL guide](sql/README.md), or [Tableau build specification](tableau/retail-tableau-redesign-build-spec.md).

---

<div align="center">

### 👩‍💻 Built by Suguna Garmidi
**Data Analyst · BI Analyst · Tableau · SQL · Python**

🛍️ *Turning retail data into clear trading, inventory, and margin decisions.*

</div>

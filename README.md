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
> Images below are **screenshots of the published Tableau workbook**.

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
| First-choice stockout events | 2,162 · peak 367 in week of 16 Dec |
| Slow SKUs under 70% sell-through | 39 |
| Discounts given | $80,233 |
| Promotion unit lift | +48.6% pooled · +41.2% median |
| Margin-positive promotions | 0 of 10 |

## 🖥️ Explore the five pages

### 1️⃣ 📈 How did the business do in 2024?
Weekly revenue, a fully labelled category treemap, and regional results. Q4 weekly revenue averaged $47,886 (+44% vs Jan–Sep), while 88.9% of first-choice stockouts fell in Oct–Dec as holiday demand rose against fixed opening stock with no replenishment in this synthetic model.

![Executive KPI — actual Tableau dashboard](screenshots/01-executive-kpi-actual-tableau.png)

### 2️⃣ 👟 Which categories make the money?
Category revenue bars in consistent category colours, named margin bubbles, and cumulative SKU revenue with an 80% reference line. The top 10 SKUs contribute 15.6%; 126 SKUs reach 80.3%.

![Sales and Categories — actual Tableau dashboard](screenshots/02-sales-categories-actual-tableau.png)

### 3️⃣ 🗺️ Which stores sell the most?
A colour-by-region store map and all 20 stores ranked by revenue with a $94,807 median line. Atlanta leads at $113,723; Denver is lowest at $79,186. Margin (48.0–48.9%) and basket size are almost the same everywhere.

![Store Performance — actual Tableau dashboard](screenshots/03-store-performance-actual-tableau.png)

### 4️⃣ 📦 Where is stock a problem?
Category sell-through distributions, weekly first-choice stockouts, inventory risk, and the slowest SKUs. Stockouts total 2,162 and peak at 367 in the week of 16 Dec; 88.9% fell in Oct–Dec. Swim is the demand problem at 54.5% sell-through.

![Inventory — actual Tableau dashboard](screenshots/04-inventory-actual-tableau.png)

### 5️⃣ 🏷️ Did promotions make money?
Baseline-versus-promotion unit performance, discount depth, margin impact, and all ten promotions in one table. Volume rose, but none of the ten promotions was margin-positive.

![Promotions and Margin — actual Tableau dashboard](screenshots/05-promotions-margin-actual-tableau.png)

## 🎨 Design choices

- Colourful and clear: one plain question and one takeaway per page, jargon explained on the page
- Colour means something — each category and region keeps its colour across every chart, map and table
- Every treemap tile and bubble point labelled by name; clean field names with units
- Ranked store bars with a median line instead of clustered scatter/bubble charts
- **One full-width detail table per page**

## 🛠️ Techniques

- Tableau Public dashboards, calculated fields, maps, treemaps, box plots, bubbles, and detail tables
- Python metric computation from source CSVs
- BigQuery Standard SQL for KPIs, weekly trends, category/region rollups, SKUs, promotion lift, and sell-through diagnosis
- Weighted ratios, reconciled grains, and separate Tableau sheets to avoid row-joining unlike grains

## ⚠️ Honest caveats

- Promotion baseline is 14 days before plus 14 days after each promotion, excluding overlapping in-scope promotion days and days outside the data. Cannibalisation and pull-forward are not measured, so lift is **not proven causal incrementality**.
- Unit lift is not revenue lift, and promotion margin impacts are not summed into a causal total.
- Stockouts count each demand item once when its first-choice SKU was unavailable; they are events, not lost-sales dollars. The synthetic model starts with fixed Dec 2023 stock and never replenishes.
- Sell-through is units sold divided by units received; it is not inventory turnover.
- The data contains no targets, prior year, footfall, supplier lead times, staffing, channel performance, GMROI, or weeks of cover, so none are invented.

## 📂 Repository structure

```text
data/          Synthetic source CSVs + Tableau-ready workbook data
docs/          Data source and data dictionary
scripts/       Python metric computation
sql/           BigQuery setup and analysis queries
tableau/       Background theme and final build specification
screenshots/   Actual Tableau dashboard screenshots
README.md
```

Start with [the data source](docs/DATA_SOURCE.md), [data dictionary](docs/DATA_DICTIONARY.md), [SQL guide](sql/README.md), or [Tableau build specification](tableau/retail-tableau-redesign-build-spec.md).

---

<div align="center">

### 👩‍💻 Built by Suguna Garmidi
**Data Analyst · BI Analyst · Tableau · SQL · Python**

🛍️ *Turning retail data into clear trading, inventory, and margin decisions.*

</div>

#!/usr/bin/env python3
"""
Compute every metric for the retail sales performance dashboard from the
CSV files in data/ and write aggregated JSON/JS metric outputs for checking.

Metric definitions (identical to the BigQuery SQL in sql/):
- Revenue: SUM(sale_price) over order_items with status = 'Complete'.
- Gross margin: revenue - SUM(product cost) over the same items.
- Gross margin %: gross margin / revenue.
- Sell-through rate: inventory_items with sold_at NOT NULL /
  all inventory_items (units sold net of returns/cancels / units received).
- Promotional lift: for each promo, average daily units sold in the promo
  window for in-scope categories vs the same categories' average daily
  units in the 14 days before + 14 days after the window, excluding days
  that overlap any other promo. Revenue lift uses net revenue (after
  discount); margin impact compares promo gross margin $ to the baseline
  daily margin $ x promo days.
- AOV: revenue / distinct Complete orders.
- Stockout events: recorded at generation time when demand picked an SKU
  with no inventory left (data/stockouts.csv).

Also prints a "README NUMBERS" block: every figure the README and the
dashboard quotes comes from this output. Recompute and
re-paste if the data is ever regenerated.

Usage:
    python scripts/compute_metrics.py
"""

import json
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")


def money(x):
    return round(float(x), 2)


def pct(x):
    return round(float(x) * 100, 1)


def main():
    orders = pd.read_csv(f"{DATA}/orders.csv", parse_dates=["created_at"])
    items = pd.read_csv(f"{DATA}/order_items.csv", parse_dates=["created_at"])
    products = pd.read_csv(f"{DATA}/products.csv")
    stores = pd.read_csv(f"{DATA}/stores.csv")
    dcs = pd.read_csv(f"{DATA}/distribution_centers.csv")
    inventory = pd.read_csv(f"{DATA}/inventory_items.csv")
    promos = pd.read_csv(f"{DATA}/promo_calendar.csv",
                         parse_dates=["start_date", "end_date"])
    stockouts = pd.read_csv(f"{DATA}/stockouts.csv")

    complete = items[items["status"] == "Complete"].copy()
    sales = complete.merge(
        products[["id", "cost", "category", "name", "brand", "sku",
                  "retail_price", "distribution_center_id"]],
        left_on="product_id", right_on="id", suffixes=("", "_prod"))
    sales = sales.merge(orders[["order_id", "store_id"]], on="order_id")
    sales = sales.merge(stores[["id", "name", "region"]],
                        left_on="store_id", right_on="id",
                        suffixes=("", "_store"))
    sales = sales.rename(columns={"name_store": "store_name"})
    sales["margin"] = sales["sale_price"] - sales["cost"]
    sales["week_start"] = (sales["created_at"]
                           - pd.to_timedelta(sales["created_at"].dt.weekday,
                                             unit="D")).dt.normalize()
    sales["date"] = sales["created_at"].dt.normalize()

    dc_region = dict(zip(dcs["id"], dcs["region"]))
    inventory["region"] = inventory["product_distribution_center_id"].map(
        dc_region)
    inventory["sold"] = inventory["sold_at"].notna()

    # ------------------------------------------------------------- KPIs
    revenue = sales["sale_price"].sum()
    gross_margin = sales["margin"].sum()
    margin_pct = gross_margin / revenue
    units_sold = len(sales)
    n_orders = sales["order_id"].nunique()
    aov = revenue / n_orders
    total_discount = sales["discount_amount"].sum()
    promo_items = sales[sales["promo_id"].notna()]
    promo_revenue = promo_items["sale_price"].sum()
    sell_through = inventory["sold"].mean()
    return_rate = (orders["status"] == "Returned").mean()
    cancel_rate = (orders["status"] == "Cancelled").mean()
    list_revenue = sales["retail_price"].sum()
    avg_discount_rate = total_discount / list_revenue

    # ------------------------------------------------------------ weekly
    weekly = (sales.groupby("week_start")
              .agg(revenue=("sale_price", "sum"),
                   margin=("margin", "sum"),
                   units=("id", "count"),
                   orders=("order_id", "nunique"))
              .reset_index())
    # Full 52-week spine so weeks with no sales still render.
    spine = pd.DataFrame({"week_start": pd.date_range(
        "2024-01-01", periods=52, freq="7D")})
    weekly = spine.merge(weekly, on="week_start", how="left").fillna(0)
    weekly["margin_pct"] = np.where(weekly["revenue"] > 0,
                                    weekly["margin"] / weekly["revenue"], 0)

    def promos_in_week(ws):
        we = ws + pd.Timedelta(days=6)
        names = [r["promo_name"] for _, r in promos.iterrows()
                 if r["start_date"] <= we and r["end_date"] >= ws]
        return "; ".join(names) if names else None

    weekly["promos"] = weekly["week_start"].apply(promos_in_week)
    peak_week = weekly.loc[weekly["revenue"].idxmax()]
    trough_week = weekly.loc[weekly["revenue"].idxmin()]

    # ------------------------------------------- weekly x category x region
    wd = (sales.groupby(["week_start", "category", "region"])
          .agg(revenue=("sale_price", "sum"),
               margin=("margin", "sum"),
               units=("id", "count"))
          .reset_index())
    weekly_detail = [{
        "week": d.strftime("%Y-%m-%d"),
        "category": r["category"], "region": r["region"],
        "revenue": money(r["revenue"]), "margin": money(r["margin"]),
        "units": int(r["units"])}
        for _, r in wd.iterrows() for d in [r["week_start"]]]

    # ------------------------------------------------- category x region
    cat_region = (sales.groupby(["category", "region"])
                  .agg(revenue=("sale_price", "sum"),
                       margin=("margin", "sum"),
                       units=("id", "count"))
                  .reset_index())
    inv_cr = (inventory.groupby(["product_category", "region"])
              .agg(received=("id", "count"), sold=("sold", "sum"))
              .reset_index())
    cat_region = cat_region.merge(
        inv_cr, left_on=["category", "region"],
        right_on=["product_category", "region"], how="left")
    cat_region["margin_pct"] = cat_region["margin"] / cat_region["revenue"]
    cat_region["sell_through"] = cat_region["sold"] / cat_region["received"]

    # -------------------------------------------------------- categories
    cats = (sales.groupby("category")
            .agg(revenue=("sale_price", "sum"), margin=("margin", "sum"),
                 units=("id", "count"), avg_price=("sale_price", "mean"))
            .reset_index())
    inv_cat = (inventory.groupby("product_category")
               .agg(received=("id", "count"), sold=("sold", "sum"))
               .reset_index())
    cats = cats.merge(inv_cat, left_on="category",
                      right_on="product_category", how="left")
    cats["margin_pct"] = cats["margin"] / cats["revenue"]
    cats["sell_through"] = cats["sold"] / cats["received"]
    cats["revenue_share"] = cats["revenue"] / revenue
    so_cat = stockouts.groupby("category")["stockout_events"].sum()
    cats["stockouts"] = cats["category"].map(so_cat).fillna(0).astype(int)
    cats = cats.sort_values("revenue", ascending=False)

    # ------------------------------------------------------------ regions
    regs = (sales.groupby("region")
            .agg(revenue=("sale_price", "sum"), margin=("margin", "sum"),
                 units=("id", "count"), orders=("order_id", "nunique"))
            .reset_index())
    inv_reg = (inventory.groupby("region")
               .agg(received=("id", "count"), sold=("sold", "sum"))
               .reset_index())
    regs = regs.merge(inv_reg, on="region", how="left")
    regs["margin_pct"] = regs["margin"] / regs["revenue"]
    regs["sell_through"] = regs["sold"] / regs["received"]
    regs["revenue_share"] = regs["revenue"] / revenue
    regs["aov"] = regs["revenue"] / regs["orders"]
    regs = regs.sort_values("revenue", ascending=False)

    # ------------------------------------------------------------- stores
    sts = (sales.groupby(["store_id", "store_name", "region"])
           .agg(revenue=("sale_price", "sum"), margin=("margin", "sum"),
                units=("id", "count"), orders=("order_id", "nunique"))
           .reset_index())
    sts["margin_pct"] = sts["margin"] / sts["revenue"]
    sts["aov"] = sts["revenue"] / sts["orders"]
    sts = sts.sort_values("revenue", ascending=False)

    # ---------------------------------------------------------------- SKUs
    skus = (sales.groupby(["product_id", "sku", "name", "brand", "category"])
            .agg(revenue=("sale_price", "sum"), margin=("margin", "sum"),
                 units=("id", "count"), avg_price=("sale_price", "mean"))
            .reset_index())
    inv_sku = (inventory.groupby("product_id")
               .agg(received=("id", "count"), sold=("sold", "sum"))
               .reset_index())
    skus = skus.merge(inv_sku, on="product_id", how="left")
    skus["margin_pct"] = skus["margin"] / skus["revenue"]
    skus["sell_through"] = skus["sold"] / skus["received"]
    skus = skus.sort_values("revenue", ascending=False)
    top_skus = skus.head(10)
    bottom_skus = skus.sort_values("revenue").head(10)

    # ---------------------------------------------- SKU x region / x store
    sku_region = (sales.groupby(["region", "product_id", "sku", "name",
                                 "category"])
                  .agg(revenue=("sale_price", "sum"),
                       margin=("margin", "sum"),
                       units=("id", "count"))
                  .reset_index())
    inv_rp = (inventory.groupby(["region", "product_id"])
              .agg(received=("id", "count"), sold=("sold", "sum"))
              .reset_index())
    sku_region = sku_region.merge(inv_rp, on=["region", "product_id"],
                                  how="left")
    sku_region[["received", "sold"]] = sku_region[["received", "sold"]].fillna(0)
    sku_store = (sales.groupby(["store_id", "product_id", "sku", "name",
                                "category"])
                 .agg(revenue=("sale_price", "sum"), units=("id", "count"))
                 .reset_index())
    # Drill-down only shows a store's top 10 SKUs: trim to keep the
    # dashboard payload small (4574 rows -> 200).
    sku_store = (sku_store.sort_values(["store_id", "revenue"],
                                       ascending=[True, False])
                 .groupby("store_id").head(10))

    # ------------------------------------------------------- promo analysis
    # Daily unit/revenue/margin series per category for baseline windows.
    daily = (sales.groupby(["date", "category"])
             .agg(units=("id", "count"), revenue=("sale_price", "sum"),
                  margin=("margin", "sum"))
             .reset_index())
    all_dates = pd.date_range("2024-01-01", "2024-12-29", freq="D")

    def promo_days_mask(start, end, cats):
        return ((daily["date"] >= start) & (daily["date"] <= end)
                & (daily["category"].isin(cats) if cats != ["All"]
                   else True))

    promo_rows = []
    for _, p in promos.iterrows():
        cats_in = (list(CATEGORIES) if p["categories"] == "All"
                   else p["categories"].split(";"))
        n_days = (p["end_date"] - p["start_date"]).days + 1
        pm = promo_days_mask(p["start_date"], p["end_date"], cats_in)
        promo_slice = daily[pm]
        promo_units_day = promo_slice["units"].sum() / n_days
        promo_rev_day = promo_slice["revenue"].sum() / n_days
        promo_margin_day = promo_slice["margin"].sum() / n_days
        # Baseline: 14 days before + 14 days after, excluding any day that
        # overlaps ANY promo for those categories.
        before = pd.date_range(p["start_date"] - pd.Timedelta(days=14),
                               p["start_date"] - pd.Timedelta(days=1))
        after = pd.date_range(p["end_date"] + pd.Timedelta(days=1),
                              p["end_date"] + pd.Timedelta(days=14))
        base_days = [d for d in list(before) + list(after)
                     if d in set(all_dates)]
        promo_day_set = set()
        for _, q in promos.iterrows():
            qcats = (list(CATEGORIES) if q["categories"] == "All"
                     else q["categories"].split(";"))
            if set(qcats) & set(cats_in) or "All" in qcats:
                promo_day_set |= set(pd.date_range(q["start_date"],
                                                   q["end_date"]))
        base_days = [d for d in base_days if d not in promo_day_set]
        bm = (daily["date"].isin(base_days)
              & (daily["category"].isin(cats_in) if cats_in != list(CATEGORIES)
                 else True))
        base_slice = daily[bm]
        base_units_day = base_slice["units"].sum() / max(len(base_days), 1)
        base_rev_day = base_slice["revenue"].sum() / max(len(base_days), 1)
        base_margin_day = base_slice["margin"].sum() / max(len(base_days), 1)
        units_lift = ((promo_units_day - base_units_day) / base_units_day
                      if base_units_day else 0)
        rev_lift = ((promo_rev_day - base_rev_day) / base_rev_day
                    if base_rev_day else 0)
        margin_delta = (promo_margin_day - base_margin_day) * n_days
        discount_given = sales.loc[
            sales["promo_id"] == p["promo_id"],
            "discount_amount"].sum()
        if units_lift < 0.05:
            verdict = "Discounting without lift"
        elif rev_lift > 0 and margin_delta > 0:
            verdict = "Effective — volume and margin up"
        elif rev_lift > 0:
            verdict = "Volume up, margin down"
        else:
            verdict = "Ineffective — revenue fell"
        promo_rows.append({
            "promo_id": p["promo_id"],
            "promo_name": p["promo_name"],
            "start": p["start_date"].strftime("%Y-%m-%d"),
            "end": p["end_date"].strftime("%Y-%m-%d"),
            "discount_pct": round(float(p["discount_pct"]) * 100, 0),
            "categories": p["categories"],
            "days": n_days,
            "units_lift_pct": round(units_lift * 100, 1),
            "revenue_lift_pct": round(rev_lift * 100, 1),
            "promo_units_per_day": round(promo_units_day, 1),
            "baseline_units_per_day": round(base_units_day, 1),
            "margin_delta": money(margin_delta),
            "discount_given": money(discount_given),
            "verdict": verdict,
        })
    promo_df = pd.DataFrame(promo_rows)

    # Pooled promo lift: all promo-item days vs baseline days is complex;
    # use the unit-weighted mean of per-promo unit lifts as the headline.
    pooled_lift = float(np.average(
        promo_df["units_lift_pct"],
        weights=promo_df["promo_units_per_day"] * promo_df["days"]))
    effective = promo_df[promo_df["verdict"].str.startswith("Effective")]
    weak = promo_df[promo_df["verdict"] == "Discounting without lift"]
    ineffective = promo_df[promo_df["verdict"] == "Ineffective — revenue fell"]
    # Closest to margin-neutral among promos that actually lifted volume
    # (a promo that did nothing is trivially margin-neutral and is not a
    # format worth repeating).
    lifted = promo_df[promo_df["units_lift_pct"] > 10]
    best_margin_promo = (lifted if len(lifted) else promo_df).loc[
        (lifted if len(lifted) else promo_df)["margin_delta"].idxmax()]
    bf = promo_df[promo_df["promo_id"] == "P009"].iloc[0]
    hol = promo_df[promo_df["promo_id"] == "P010"].iloc[0]

    # ------------------------------------------------- sell-through diagnosis
    # Stock problem: high sell-through + stockouts. Demand problem: low
    # sell-through + few stockouts.
    cats["diagnosis"] = np.where(
        (cats["sell_through"] >= 0.80) & (cats["stockouts"] >= 20),
        "Stock problem — demand exceeded supply",
        np.where(cats["sell_through"] < 0.70,
                 "Demand problem — slow mover",
                 "Balanced"))
    stock_problem_cats = cats[cats["diagnosis"].str.startswith("Stock")]
    demand_problem_cats = cats[cats["diagnosis"].str.startswith("Demand")]
    total_stockouts = int(stockouts["stockout_events"].sum())

    # ------------------------------------------------------------ insights
    top_cat = cats.iloc[0]
    top_region = regs.iloc[0]
    bottom_region = regs.iloc[-1]
    best_margin_cat = cats.loc[cats["margin_pct"].idxmax()]
    worst_margin_cat = cats.loc[cats["margin_pct"].idxmin()]
    best_promo = promo_df.loc[promo_df["units_lift_pct"].idxmax()]
    worst_promo = promo_df.loc[promo_df["units_lift_pct"].idxmin()]
    # Regional gap driver: is the top-vs-bottom gap about order volume or
    # basket size? Compare the ratios and state whichever actually drives it.
    rev_ratio = top_region["revenue"] / bottom_region["revenue"]
    ord_ratio = top_region["orders"] / bottom_region["orders"]
    aov_ratio = top_region["aov"] / bottom_region["aov"]
    if abs(aov_ratio - 1) < 0.05 and ord_ratio > 1.05:
        gap_title = "Regional gaps are about volume, not basket"
        gap_driver = (f"The gap is driven by order volume "
                      f"({ord_ratio:.1f}x the orders); basket size is "
                      f"nearly identical (AOV differs by only "
                      f"{abs(aov_ratio - 1):.1%})")
    elif abs(ord_ratio - 1) < 0.05 and aov_ratio > 1.05:
        gap_title = "Regional gaps are about basket, not volume"
        gap_driver = (f"The gap is driven by basket size "
                      f"(AOV {aov_ratio:.1f}x); order volume is nearly "
                      f"identical ({ord_ratio:.1f}x the orders)")
    elif ord_ratio >= aov_ratio * 1.5:
        gap_title = "Regional gaps are about volume, not basket"
        gap_driver = (f"The gap is driven by order volume "
                      f"({ord_ratio:.1f}x the orders), not basket size "
                      f"(AOV differs by only {abs(aov_ratio - 1):.1%})")
    elif aov_ratio >= ord_ratio * 1.5:
        gap_title = "Regional gaps are about basket, not volume"
        gap_driver = (f"The gap is driven by basket size "
                      f"(AOV {aov_ratio:.1f}x), not order volume "
                      f"({ord_ratio:.1f}x the orders)")
    else:
        gap_title = "Regional gaps are about volume and basket"
        gap_driver = (f"Both volume ({ord_ratio:.1f}x the orders) and "
                      f"basket (AOV {aov_ratio:.1f}x) contribute")
    # Sell-through wording: list the categories when there are few, count
    # them when most of the assortment is affected.
    if len(stock_problem_cats) >= 5:
        stock_txt = (f"{len(stock_problem_cats)} of {len(cats)} categories "
                     f"show high sell-through plus stockouts, i.e. "
                     f"understocked")
    elif len(stock_problem_cats):
        stock_txt = (f"{', '.join(stock_problem_cats['category'])} "
                     f"{'show' if len(stock_problem_cats) != 1 else 'shows'} "
                     f"high sell-through plus stockouts, i.e. understocked")
    else:
        stock_txt = "No category shows high sell-through plus stockouts"
    if len(demand_problem_cats):
        demand_txt = (f"{', '.join(demand_problem_cats['category'])} "
                      f"{'are' if len(demand_problem_cats) != 1 else 'is'} "
                      f"the exception: low sell-through with few stockouts, "
                      f"a genuine demand shortfall — cut buys there before "
                      f"cutting elsewhere.")
    else:
        demand_txt = "No category shows a pure demand shortfall."
    # Promo wording: handle the case where no promo grew margin dollars,
    # and one vs several revenue-losing promos.
    if len(effective):
        effective_txt = (f"only {len(effective)} of {len(promo_df)} "
                         f"promotions grew both units and margin dollars "
                         f"({', '.join(effective['promo_name'])}). ")
    else:
        effective_txt = (f"not one of the {len(promo_df)} promotions grew "
                         f"margin dollars — every promo bought units at the "
                         f"cost of margin. The closest was "
                         f"{best_margin_promo['promo_name']} "
                         f"({best_margin_promo['margin_delta']:+,.0f} margin "
                         f"dollars on "
                         f"{best_margin_promo['units_lift_pct']:+.1f}% "
                         f"units). ")
    if len(ineffective) == 1:
        ineff = ineffective.iloc[0]
        ineffective_txt = (f"{ineff['promo_name']} is the cautionary tale: "
                           f"units up {ineff['units_lift_pct']:+.1f}% yet "
                           f"revenue fell "
                           f"{abs(ineff['revenue_lift_pct']):.1f}% — a "
                           f"{ineff['discount_pct']:.0f}% discount too deep "
                           f"for the volume it bought. ")
    elif len(ineffective) > 1:
        parts = [f"{r['promo_name']} (units "
                 f"{r['units_lift_pct']:+.1f}%, revenue "
                 f"{r['revenue_lift_pct']:+.1f}%)"
                 for _, r in ineffective.iterrows()]
        ineffective_txt = (f"{len(ineffective)} promos lost revenue "
                           f"outright despite lifting units: "
                           f"{'; '.join(parts)} — discounts too deep for "
                           f"the volume they bought. ")
    else:
        ineffective_txt = ""

    best_store = sts.iloc[0]
    worst_store = sts.iloc[-1]
    top_sku = top_skus.iloc[0]

    insights = [
        {
            "title": "Revenue is concentrated, margin is not",
            "text": (
                f"{top_cat['category']} is the largest category at "
                f"${top_cat['revenue']:,.0f} "
                f"({top_cat['revenue_share']:.1%} of revenue), but its "
                f"margin is {top_cat['margin_pct']:.1%}, below the "
                f"company average of {margin_pct:.1%}. "
                f"{best_margin_cat['category']} earns the highest margin "
                f"at {best_margin_cat['margin_pct']:.1%} on "
                f"${best_margin_cat['revenue']:,.0f} of revenue. "
                f"Growth in {top_cat['category']} adds revenue faster "
                f"than profit; growth in {best_margin_cat['category']} "
                f"does the opposite."),
        },
        {
            "title": "Sell-through: a stock problem, not a demand problem",
            "text": (
                f"Overall sell-through is {sell_through:.1%} with "
                f"{total_stockouts:,} recorded stockout events — demand "
                f"hit empty shelves. {stock_txt}. {demand_txt}"),
        },
        {
            "title": "Promotions bought volume, not profit",
            "text": (
                f"Promotions drove {promo_revenue / revenue:.1%} of "
                f"revenue and cost ${total_discount:,.0f} in discounts, "
                f"but {effective_txt}"
                f"{best_promo['promo_name']} posted the biggest unit lift "
                f"(+{best_promo['units_lift_pct']:.1f}% units/day). "
                f"{ineffective_txt}"
                f"Black Friday (+{bf['units_lift_pct']:.1f}% units) cost "
                f"${abs(bf['margin_delta']):,.0f} in margin dollars and "
                f"Holiday Sale ${abs(hol['margin_delta']):,.0f}: sitewide "
                f"depth buys volume, not profit. "
                f"{worst_promo['promo_name']} was the weakest lift "
                f"({worst_promo['units_lift_pct']:+.1f}% units/day). "
                f"Lift is measured against adjacent weeks, so a seasonal "
                f"promo reads high when it rides a seasonal ramp — treat "
                f"Swim and Outerwear lifts as directional. Next cycle: "
                f"keep category promos at 15–25% depth and test shallower "
                f"sitewide depth before repeating 30% off."),
        },
        {
            "title": gap_title,
            "text": (
                f"{top_region['region']} leads at "
                f"${top_region['revenue']:,.0f} "
                f"({top_region['revenue_share']:.1%} of revenue, AOV "
                f"${top_region['aov']:.2f}); {bottom_region['region']} "
                f"trails at ${bottom_region['revenue']:,.0f} "
                f"({bottom_region['revenue_share']:.1%}, AOV "
                f"${bottom_region['aov']:.2f}). {gap_driver}. "
                f"The top store, "
                f"{best_store['store_name']}, did "
                f"${best_store['revenue']:,.0f} — "
                f"{best_store['revenue'] / worst_store['revenue']:.1f}x "
                f"the lowest store ({worst_store['store_name']}, "
                f"${worst_store['revenue']:,.0f}). Compare assortment and "
                f"staffing at the bottom stores before assuming the gap "
                f"is footfall."),
        },
        {
            "title": "Peak week sets the staffing bar",
            "text": (
                f"The peak week ({peak_week['week_start'].date()}) did "
                f"${peak_week['revenue']:,.0f} — "
                f"{peak_week['revenue'] / weekly['revenue'].mean():.1f}x "
                f"the weekly average of ${weekly['revenue'].mean():,.0f} — "
                f"and it was a promo week "
                f"({peak_week['promos']}). Plan inventory and staffing "
                f"for promo peaks, not for the average week."),
        },
        {
            "title": "Recommended next actions",
            "text": (
                f"1) Reallocate buys toward "
                f"{', '.join(stock_problem_cats['category']) if len(stock_problem_cats) <= 5 else 'high sell-through categories'} "
                f"and away from slow movers. 2) Repeat "
                f"{best_margin_promo['promo_name']}-style promotions (the "
                f"closest to margin-neutral); don't repeat "
                f"the weakest format ({worst_promo['promo_name']}) without "
                f"reworking it. "
                f"3) Audit the bottom stores' assortment against "
                f"{best_store['store_name']}. 4) Watch "
                f"{worst_margin_cat['category']} margin "
                f"({worst_margin_cat['margin_pct']:.1%}, the lowest) — "
                f"test a smaller discount depth there before the next "
                f"promo cycle."),
        },
    ]

    # ------------------------------------------------------------ payload
    data = {
        "meta": {
            "title": "Retail Sales Performance Dashboard",
            "period": "2024-01-01 to 2024-12-29 (52 weeks)",
            "data_note": ("Synthetic sample data generated to match the "
                          "thelook_ecommerce schema (see data/DATA_SOURCE.md)."),
            "generated_from": "scripts/compute_metrics.py",
        },
        "kpis": {
            "total_revenue": money(revenue),
            "gross_margin": money(gross_margin),
            "gross_margin_pct": pct(margin_pct),
            "sell_through_pct": pct(sell_through),
            "promo_lift_pct": round(pooled_lift, 1),
            "units_sold": int(units_sold),
            "orders": int(n_orders),
            "aov": money(aov),
            "total_discount": money(total_discount),
            "avg_discount_rate_pct": pct(avg_discount_rate),
            "promo_revenue_share_pct": pct(promo_revenue / revenue),
            "return_rate_pct": pct(return_rate),
            "cancel_rate_pct": pct(cancel_rate),
            "units_received": int(len(inventory)),
            "stockout_events": total_stockouts,
        },
        "weekly": [{
            "week_start": r["week_start"].strftime("%Y-%m-%d"),
            "revenue": money(r["revenue"]),
            "margin": money(r["margin"]),
            "margin_pct": round(float(r["margin_pct"]) * 100, 1),
            "units": int(r["units"]),
            "orders": int(r["orders"]),
            "promos": r["promos"],
        } for _, r in weekly.iterrows()],
        "weekly_detail": weekly_detail,
        "category_region": [{
            "category": r["category"], "region": r["region"],
            "revenue": money(r["revenue"]), "margin": money(r["margin"]),
            "margin_pct": round(float(r["margin_pct"]) * 100, 1),
            "units": int(r["units"]),
            "units_received": int(r["received"]),
            "units_sold": int(r["sold"]),
            "sell_through_pct": round(float(r["sell_through"]) * 100, 1),
        } for _, r in cat_region.iterrows()],
        "categories": [{
            "category": r["category"],
            "revenue": money(r["revenue"]),
            "revenue_share_pct": round(float(r["revenue_share"]) * 100, 1),
            "margin": money(r["margin"]),
            "margin_pct": round(float(r["margin_pct"]) * 100, 1),
            "units": int(r["units"]),
            "avg_price": money(r["avg_price"]),
            "sell_through_pct": round(float(r["sell_through"]) * 100, 1),
            "stockouts": int(r["stockouts"]),
            "diagnosis": r["diagnosis"],
        } for _, r in cats.iterrows()],
        "regions": [{
            "region": r["region"],
            "revenue": money(r["revenue"]),
            "revenue_share_pct": round(float(r["revenue_share"]) * 100, 1),
            "margin": money(r["margin"]),
            "margin_pct": round(float(r["margin_pct"]) * 100, 1),
            "units": int(r["units"]),
            "orders": int(r["orders"]),
            "aov": money(r["aov"]),
            "sell_through_pct": round(float(r["sell_through"]) * 100, 1),
        } for _, r in regs.iterrows()],
        "stores": [{
            "store_id": int(r["store_id"]),
            "store_name": r["store_name"],
            "region": r["region"],
            "revenue": money(r["revenue"]),
            "margin": money(r["margin"]),
            "margin_pct": round(float(r["margin_pct"]) * 100, 1),
            "units": int(r["units"]),
            "orders": int(r["orders"]),
            "aov": money(r["aov"]),
        } for _, r in sts.iterrows()],
        "top_skus": [{
            "sku": r["sku"], "name": r["name"], "brand": r["brand"],
            "category": r["category"],
            "revenue": money(r["revenue"]),
            "units": int(r["units"]),
            "margin_pct": round(float(r["margin_pct"]) * 100, 1),
            "sell_through_pct": round(float(r["sell_through"]) * 100, 1),
        } for _, r in top_skus.iterrows()],
        "bottom_skus": [{
            "sku": r["sku"], "name": r["name"], "brand": r["brand"],
            "category": r["category"],
            "revenue": money(r["revenue"]),
            "units": int(r["units"]),
            "margin_pct": round(float(r["margin_pct"]) * 100, 1),
            "sell_through_pct": round(float(r["sell_through"]) * 100, 1),
        } for _, r in bottom_skus.iterrows()],
        "sku_region": [{
            "region": r["region"], "sku": r["sku"], "name": r["name"],
            "category": r["category"],
            "revenue": money(r["revenue"]), "margin": money(r["margin"]),
            "units": int(r["units"]),
            "units_received": int(r["received"]),
            "units_sold": int(r["sold"]),
        } for _, r in sku_region.iterrows()],
        "sku_store": [{
            "store_id": int(r["store_id"]), "sku": r["sku"],
            "name": r["name"], "category": r["category"],
            "revenue": money(r["revenue"]), "units": int(r["units"]),
        } for _, r in sku_store.iterrows()],
        "promos": promo_rows,
        "insights": insights,
    }

    with open(f"{DATA}/dashboard_data.json", "w") as f:
        json.dump(data, f, indent=2)
    with open(f"{DATA}/dashboard_data.js", "w") as f:
        f.write("/* Aggregated dashboard data. Generated by "
                "scripts/compute_metrics.py — do not edit by hand. */\n")
        f.write("const DASHBOARD_DATA = ")
        json.dump(data, f, indent=2)
        f.write(";\n")

    # --------------------------------------------------- README numbers
    print("=" * 70)
    print("README NUMBERS — paste these exact values (recompute if data changes)")
    print("=" * 70)
    print(f"Total revenue: ${revenue:,.2f}")
    print(f"Gross margin: ${gross_margin:,.2f} ({margin_pct:.1%})")
    print(f"Sell-through: {sell_through:.1%} "
          f"({inventory['sold'].sum():,} / {len(inventory):,} units)")
    print(f"Pooled promo lift (units/day): +{pooled_lift:.1f}%")
    print(f"Units sold: {units_sold:,} | Orders: {n_orders:,} | "
          f"AOV: ${aov:,.2f}")
    print(f"Total discounts given: ${total_discount:,.2f} "
          f"({avg_discount_rate:.1%} of list price)")
    print(f"Promo revenue share: {promo_revenue / revenue:.1%} "
          f"(${promo_revenue:,.2f})")
    print(f"Return rate: {return_rate:.1%} | Cancel rate: {cancel_rate:.1%}")
    print(f"Stockout events: {total_stockouts:,}")
    print(f"Peak week: {peak_week['week_start'].date()} "
          f"${peak_week['revenue']:,.2f} ({peak_week['promos']})")
    print(f"Trough week: {trough_week['week_start'].date()} "
          f"${trough_week['revenue']:,.2f}")
    print(f"Weekly avg revenue: ${weekly['revenue'].mean():,.2f}")
    print("\nCategories (revenue, share, margin%, sell-through%, stockouts):")
    for _, r in cats.iterrows():
        print(f"  {r['category']}: ${r['revenue']:,.0f}, "
              f"{r['revenue_share']:.1%}, {r['margin_pct']:.1%}, "
              f"{r['sell_through']:.1%}, {int(r['stockouts'])} — "
              f"{r['diagnosis']}")
    print("\nRegions (revenue, share, margin%, sell-through%, AOV):")
    for _, r in regs.iterrows():
        print(f"  {r['region']}: ${r['revenue']:,.0f}, "
              f"{r['revenue_share']:.1%}, {r['margin_pct']:.1%}, "
              f"{r['sell_through']:.1%}, ${r['aov']:,.2f}")
    print("\nTop 3 stores:")
    for _, r in sts.head(3).iterrows():
        print(f"  {r['store_name']} ({r['region']}): ${r['revenue']:,.0f}, "
              f"AOV ${r['aov']:,.2f}")
    print("Bottom store:")
    print(f"  {worst_store['store_name']} ({worst_store['region']}): "
          f"${worst_store['revenue']:,.0f}")
    print("\nTop 3 SKUs:")
    for _, r in top_skus.head(3).iterrows():
        print(f"  {r['sku']} {r['name']}: ${r['revenue']:,.0f}, "
              f"{int(r['units'])} units, {r['sell_through']:.1%} sell-through")
    print("Bottom 3 SKUs:")
    for _, r in bottom_skus.head(3).iterrows():
        print(f"  {r['sku']} {r['name']}: ${r['revenue']:,.0f}, "
              f"{int(r['units'])} units, {r['sell_through']:.1%} sell-through")
    print("\nPromos (units lift, revenue lift, margin delta, discount, verdict):")
    for _, r in promo_df.iterrows():
        print(f"  {r['promo_name']}: {r['units_lift_pct']:+.1f}%, "
              f"{r['revenue_lift_pct']:+.1f}%, "
              f"${r['margin_delta']:+,.0f}, ${r['discount_given']:,.0f} — "
              f"{r['verdict']}")
    print("\nWrote data/dashboard_data.json and data/dashboard_data.js")


CATEGORIES = ["Accessories", "Activewear", "Denim", "Dresses", "Footwear",
              "Hoodies & Sweatshirts", "Outerwear", "Pants", "Shirts", "Swim"]

if __name__ == "__main__":
    main()

"""
Generates a static dashboard image (PNG) summarizing the customer360_dw
tables -- mirroring the KPI cards / charts you'd build in Power BI or
Looker Studio:

    - Total Customers, Revenue, Avg CLV, Churn Rate KPI cards
    - Customer segment distribution
    - Churn distribution
    - Monthly revenue trend
    - Top 10 customers by revenue
    - Revenue by city

Usage:
    python generate_dashboard.py
"""

import matplotlib
matplotlib.use("Agg")

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.gridspec import GridSpec

PROCESSED_DIR = "../data/processed"
OUTPUT_PATH = "screenshots/customer360_dashboard.png"

# ---------------------------------------------------------------------
# Load tables
# ---------------------------------------------------------------------
customer360 = pd.read_csv(f"{PROCESSED_DIR}/customer360.csv")
fact_orders = pd.read_csv(f"{PROCESSED_DIR}/fact_orders.csv")
fact_orders["order_date"] = pd.to_datetime(fact_orders["order_date"])

# ---------------------------------------------------------------------
# KPIs
# ---------------------------------------------------------------------
total_customers = len(customer360)
total_revenue = customer360["revenue"].sum()
avg_clv = customer360["CLV"].mean()
churn_rate = 100 * customer360["churn_flag"].sum() / total_customers

# ---------------------------------------------------------------------
# Segment distribution
# ---------------------------------------------------------------------
segment_order = ["High Value", "Medium Value", "Low Value"]
segment_counts = customer360["segment"].value_counts().reindex(segment_order).fillna(0)

# ---------------------------------------------------------------------
# Churn distribution
# ---------------------------------------------------------------------
churn_counts = customer360["churn_flag"].value_counts()
churn_labels = ["Retained", "Churn Risk"]
churn_values = [
    churn_counts.get(False, 0),
    churn_counts.get(True, 0),
]

# ---------------------------------------------------------------------
# Monthly revenue trend
# ---------------------------------------------------------------------
fact_orders["year"] = fact_orders["order_date"].dt.year
fact_orders["month"] = fact_orders["order_date"].dt.month
monthly = (
    fact_orders.groupby(["year", "month"])["amount"]
    .sum()
    .reset_index()
    .sort_values(["year", "month"])
)
monthly["period"] = monthly["month"].astype(str).str.zfill(2) + "/" + monthly["year"].astype(str).str[-2:]

# ---------------------------------------------------------------------
# Top 10 customers by revenue
# ---------------------------------------------------------------------
top_customers = (
    customer360.sort_values("revenue", ascending=False)
    .head(10)
    .sort_values("revenue")
)
top_customer_labels = top_customers["name"]

# ---------------------------------------------------------------------
# Revenue by city
# ---------------------------------------------------------------------
by_city = (
    customer360.groupby("city")["revenue"]
    .sum()
    .sort_values(ascending=False)
)

# ---------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------
NAVY = "#1F2A44"
TEAL = "#2EC4B6"
ORANGE = "#FF9F1C"
RED = "#E63946"
GREY = "#8D99AE"
LIGHT_BG = "#F4F6FB"
CARD_BG = "#FFFFFF"
TEXT_DARK = "#1F2A44"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#E1E5EE",
    "axes.labelcolor": TEXT_DARK,
    "xtick.color": GREY,
    "ytick.color": GREY,
    "axes.titlecolor": TEXT_DARK,
})

fig = plt.figure(figsize=(16, 9), dpi=150, facecolor=LIGHT_BG)
gs = GridSpec(nrows=18, ncols=12, figure=fig, left=0.04, right=0.98, top=0.90, bottom=0.05,
              hspace=1.2, wspace=0.6)

# ---------------------------------------------------------------------
# Title bar
# ---------------------------------------------------------------------
fig.text(0.04, 0.965, "Customer 360 Analytics Dashboard", fontsize=22, fontweight="bold", color=TEXT_DARK)
fig.text(0.04, 0.94, "customer360_dw (BigQuery)  |  Customer 360 View  |  Segmentation, CLV & Churn",
         fontsize=11, color=GREY)

# ---------------------------------------------------------------------
# KPI cards
# ---------------------------------------------------------------------
kpi_data = [
    ("TOTAL CUSTOMERS", f"{total_customers:,}", TEAL),
    ("TOTAL REVENUE", f"${total_revenue:,.0f}", ORANGE),
    ("AVG CLV", f"${avg_clv:,.0f}", NAVY),
    ("CHURN RATE", f"{churn_rate:.1f}%", RED),
]

for i, (label, value, color) in enumerate(kpi_data):
    ax = fig.add_subplot(gs[0:4, i * 3:(i + 1) * 3])
    ax.set_facecolor(CARD_BG)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.add_patch(patches.Rectangle((0, 0.85), 1, 0.15, transform=ax.transAxes,
                                    color=color, clip_on=False))
    ax.text(0.06, 0.55, value, fontsize=24, fontweight="bold", color=TEXT_DARK,
            ha="left", va="center", transform=ax.transAxes)
    ax.text(0.06, 0.22, label, fontsize=11, color=GREY, ha="left", va="center",
            transform=ax.transAxes, fontweight="bold")

# ---------------------------------------------------------------------
# Monthly revenue trend (line chart)
# ---------------------------------------------------------------------
ax_trend = fig.add_subplot(gs[5:11, 0:6])
ax_trend.set_facecolor(CARD_BG)
ax_trend.plot(monthly["period"], monthly["amount"], color=TEAL, linewidth=2.5,
              marker="o", markersize=4)
ax_trend.fill_between(monthly["period"], monthly["amount"], color=TEAL, alpha=0.12)
ax_trend.set_title("Monthly Revenue Trend", fontsize=13, fontweight="bold", loc="left", pad=10)
ax_trend.set_xticks(monthly["period"][::2])
ax_trend.tick_params(axis="x", rotation=45, labelsize=8)
ax_trend.tick_params(axis="y", labelsize=8)
ax_trend.grid(axis="y", color="#E1E5EE", linewidth=0.8)
ax_trend.spines[["top", "right"]].set_visible(False)
ax_trend.spines[["left", "bottom"]].set_color("#E1E5EE")

# ---------------------------------------------------------------------
# Segment distribution (donut) + Churn distribution (donut)
# ---------------------------------------------------------------------
ax_segment = fig.add_subplot(gs[5:11, 6:9])
ax_segment.set_facecolor(CARD_BG)
seg_colors = [TEAL, ORANGE, "#C7CFE2"]
wedges, _ = ax_segment.pie(
    segment_counts.values, colors=seg_colors, startangle=90,
    wedgeprops={"width": 0.42, "edgecolor": CARD_BG, "linewidth": 2},
)
ax_segment.set_title("Customer Segments", fontsize=13, fontweight="bold", loc="left", pad=10)
ax_segment.legend(
    wedges, [f"{s} ({int(c)})" for s, c in zip(segment_order, segment_counts.values)],
    loc="lower center", bbox_to_anchor=(0.5, -0.18), fontsize=8, frameon=False, ncol=1,
)

ax_churn = fig.add_subplot(gs[5:11, 9:12])
ax_churn.set_facecolor(CARD_BG)
churn_colors = [TEAL, RED]
wedges2, _ = ax_churn.pie(
    churn_values, colors=churn_colors, startangle=90,
    wedgeprops={"width": 0.42, "edgecolor": CARD_BG, "linewidth": 2},
)
ax_churn.set_title("Churn Risk", fontsize=13, fontweight="bold", loc="left", pad=10)
ax_churn.legend(
    wedges2, [f"{l} ({int(v)})" for l, v in zip(churn_labels, churn_values)],
    loc="lower center", bbox_to_anchor=(0.5, -0.18), fontsize=8, frameon=False, ncol=1,
)

# ---------------------------------------------------------------------
# Top 10 customers by revenue (horizontal bar)
# ---------------------------------------------------------------------
ax_customers = fig.add_subplot(gs[12:18, 0:6])
ax_customers.set_facecolor(CARD_BG)
colors_customers = [NAVY if i == len(top_customers) - 1 else "#B8C4E0" for i in range(len(top_customers))]
ax_customers.barh(top_customer_labels, top_customers["revenue"], color=colors_customers)
ax_customers.set_title("Top 10 Customers by Revenue", fontsize=13, fontweight="bold", loc="left", pad=10)
ax_customers.tick_params(axis="both", labelsize=8)
ax_customers.spines[["top", "right"]].set_visible(False)
ax_customers.spines[["left", "bottom"]].set_color("#E1E5EE")
ax_customers.grid(axis="x", color="#E1E5EE", linewidth=0.8)

# ---------------------------------------------------------------------
# Revenue by city (horizontal bar)
# ---------------------------------------------------------------------
ax_city = fig.add_subplot(gs[12:18, 6:12])
ax_city.set_facecolor(CARD_BG)
colors_city = [ORANGE if i == 0 else "#FFE0B3" for i in range(len(by_city))]
ax_city.barh(by_city.index[::-1], by_city.values[::-1], color=colors_city[::-1])
ax_city.set_title("Revenue by City", fontsize=13, fontweight="bold", loc="left", pad=10)
ax_city.tick_params(axis="both", labelsize=8)
ax_city.spines[["top", "right"]].set_visible(False)
ax_city.spines[["left", "bottom"]].set_color("#E1E5EE")
ax_city.grid(axis="x", color="#E1E5EE", linewidth=0.8)

# ---------------------------------------------------------------------
# Save
# ---------------------------------------------------------------------
plt.savefig(OUTPUT_PATH, facecolor=LIGHT_BG, bbox_inches="tight")
print(f"Saved dashboard image -> {OUTPUT_PATH}")

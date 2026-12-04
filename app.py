import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
from urllib.request import urlopen, Request

st.set_page_config(
    page_title="Executive BI | Retail Performance",
    page_icon="📊",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at 15% 0%, #182b4d 0, #0b1324 48%, #080f1d 100%);
        color: #e8eefc;
    }
    [data-testid="stSidebar"] {
        background: #101b30;
        border-right: 1px solid #243653;
    }
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #172744, #101b30);
        padding: 16px 18px;
        border: 1px solid #294365;
        border-radius: 14px;
    }
    h1, h2, h3 {
        color: #f2f6ff;
    }
    .block-container {
        padding-top: 2rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("📊 Executive Retail Performance Dashboard")
st.caption("Sample Superstore • Executive view of revenue, profitability, product mix and regional performance")

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_PATH = DATA_DIR / "superstore.csv"
DATA_URL = "https://raw.githubusercontent.com/StephDacu/Superstore-Dataset/main/SampleSuperstore.csv"


def ensure_dataset():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_PATH.exists() or DATA_PATH.stat().st_size < 1000:
        try:
            req = Request(DATA_URL, headers={"User-Agent": "Mozilla/5.0"})
            with urlopen(req, timeout=30) as response:
                DATA_PATH.write_bytes(response.read())
        except Exception as exc:
            st.error("Dataset download failed. Check your internet connection and refresh the app.")
            st.caption(f"Technical detail: {exc}")
            st.stop()


@st.cache_data(show_spinner="Loading and cleaning retail dataset...")
def load_data(path_string: str, modified_time: float) -> pd.DataFrame:
    df = pd.read_csv(path_string, encoding="latin1")
    df.columns = [c.strip() for c in df.columns]

    required = {
        "Sales", "Profit", "Quantity", "Discount",
        "Region", "Category", "Sub-Category", "Segment", "Ship Mode"
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))

    for col in ["Sales", "Profit", "Quantity", "Discount"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["Sales", "Profit", "Quantity", "Discount", "Region", "Category"])

    if "Order Date" in df.columns:
        parsed_dates = pd.to_datetime(df["Order Date"], errors="coerce")
        if parsed_dates.notna().any():
            df["Order Date"] = parsed_dates
            df = df.dropna(subset=["Order Date"])
            df["Year"] = df["Order Date"].dt.year
            df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
        else:
            df["Year"] = "All periods"
            df["Month"] = pd.NaT
    else:
        df["Year"] = "All periods"
        df["Month"] = pd.NaT

    df["Profit Margin"] = np.where(df["Sales"] != 0, (df["Profit"] / df["Sales"]) * 100, 0)
    return df


ensure_dataset()

try:
    data = load_data(str(DATA_PATH), DATA_PATH.stat().st_mtime)
except Exception as exc:
    st.error(f"Could not read dataset: {exc}")
    st.stop()

# Sidebar Filters
st.sidebar.header("🎛️ Dashboard Filters")
regions = sorted(data["Region"].dropna().unique().tolist())
categories = sorted(data["Category"].dropna().unique().tolist())
segments = sorted(data["Segment"].dropna().unique().tolist())
ship_modes = sorted(data["Ship Mode"].dropna().unique().tolist())

r = st.sidebar.multiselect("Region", regions, default=regions)
c = st.sidebar.multiselect("Category", categories, default=categories)
s = st.sidebar.multiselect("Customer Segment", segments, default=segments)
sm = st.sidebar.multiselect("Ship Mode", ship_modes, default=ship_modes)

has_real_years = pd.api.types.is_numeric_dtype(data["Year"])
if has_real_years:
    years = sorted(data["Year"].dropna().unique().tolist())
    y = st.sidebar.multiselect("Order Year", years, default=years)
else:
    y = None

f = data[
    data["Region"].isin(r)
    & data["Category"].isin(c)
    & data["Segment"].isin(s)
    & data["Ship Mode"].isin(sm)
]
if has_real_years and y is not None:
    f = f[f["Year"].isin(y)]

st.sidebar.divider()
st.sidebar.caption(f"Source rows: {len(data):,} | Filtered rows: {len(f):,}")

if st.sidebar.button("Reset filters", use_container_width=True):
    st.rerun()

# Empty-state handling
if f.empty:
    st.warning("No records match the selected filters. Please select at least one option in each filter.")
    st.stop()

# KPIs calculation
sales = float(f["Sales"].sum())
profit = float(f["Profit"].sum())
margin = (profit / sales * 100) if sales != 0 else 0.0
quantity = int(f["Quantity"].sum())

if "Order ID" in f.columns:
    orders_label = "Orders"
    orders_val = int(f["Order ID"].nunique())
else:
    orders_label = "Line Items"
    orders_val = int(len(f))

if "Customer ID" in f.columns:
    fourth_label = "Customers"
    fourth_val = f"{int(f['Customer ID'].nunique()):,}"
elif "Customer Name" in f.columns:
    fourth_label = "Customers"
    fourth_val = f"{int(f['Customer Name'].nunique()):,}"
else:
    fourth_label = "Avg Sale / Item"
    fourth_val = f"${float(f['Sales'].mean()):,.2f}"

avg_margin_benchmark = 12.0
margin_delta = f"{margin - avg_margin_benchmark:+.1f} pts vs 12% target"

st.subheader("Executive Snapshot")
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Sales", f"${sales:,.0f}", delta=f"{(sales / max(float(data['Sales'].sum()), 1)) * 100:.1f}% of total")
k2.metric("Total Profit", f"${profit:,.0f}", delta=f"{(profit / max(float(data['Profit'].sum()), 1)) * 100:.1f}% of total")
k3.metric("Profit Margin", f"{margin:.1f}%", delta=margin_delta)
k4.metric(orders_label, f"{orders_val:,}", delta=f"{quantity:,} units")
k5.metric(fourth_label, fourth_val)

# Automated Business Insights
st.subheader("💡 Automated Business Insights")
cp = f.groupby("Category", as_index=False)["Profit"].sum().sort_values("Profit")
rs = f.groupby("Region", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
sc_profit = f.groupby("Sub-Category", as_index=False)["Profit"].sum().sort_values("Profit")

if not cp.empty:
    weak_cat = cp.iloc[0]["Category"]
    weak_profit = float(cp.iloc[0]["Profit"])
    if weak_profit < 0:
        st.warning(f"**{weak_cat}** is currently loss-making with net profit of **${weak_profit:,.0f}**. Review discounting and cost structure.")
    else:
        st.info(f"**{weak_cat}** is the lowest profit contributor (**${weak_profit:,.0f}**); review margin drivers.")

if not rs.empty:
    top_reg = rs.iloc[0]["Region"]
    top_reg_sales = float(rs.iloc[0]["Sales"])
    st.success(f"**{top_reg}** leads revenue in the current view with **${top_reg_sales:,.0f}** in sales.")

if not sc_profit.empty and float(sc_profit.iloc[0]["Profit"]) < 0:
    st.caption(f"Lowest-profit sub-category: **{sc_profit.iloc[0]['Sub-Category']}** (${float(sc_profit.iloc[0]['Profit']):,.0f}).")

corr = f[["Discount", "Profit"]].corr().iloc[0, 1] if len(f) > 1 else np.nan
if pd.notna(corr):
    st.markdown(f"- **Discount / Profit correlation:** `{corr:.2f}` (indicates correlation in the filtered slice, not causation).")

# Visuals Row 1: Trend + Category Comparison
st.subheader("Performance Analysis")
left, right = st.columns(2)

with left:
    if f["Month"].notna().any():
        trend = f.groupby("Month", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        fig_trend = px.line(
            trend,
            x="Month",
            y=["Sales", "Profit"],
            markers=True,
            title="Monthly Sales & Profit Trend",
            color_discrete_sequence=["#42a5f5", "#36cfc9"],
        )
        fig_trend.update_layout(legend_title_text="", hovermode="x unified")
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        sub_trend = (
            f.groupby("Sub-Category", as_index=False)
            .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
            .sort_values("Sales", ascending=False)
        )
        fig_sub_trend = px.line(
            sub_trend,
            x="Sub-Category",
            y=["Sales", "Profit"],
            markers=True,
            title="Sales & Profit Trend Across Sub-Categories",
            color_discrete_sequence=["#42a5f5", "#36cfc9"],
        )
        fig_sub_trend.update_layout(legend_title_text="", hovermode="x unified", xaxis_tickangle=-35)
        st.plotly_chart(fig_sub_trend, use_container_width=True)

with right:
    cat = f.groupby("Category", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    fig_cat = px.bar(
        cat,
        x="Category",
        y=["Sales", "Profit"],
        barmode="group",
        title="Sales vs Profit by Category",
        color_discrete_sequence=["#42a5f5", "#36cfc9"],
    )
    st.plotly_chart(fig_cat, use_container_width=True)

# Visuals Row 2: Regional Performance + Discount vs Profit Relationship
left2, right2 = st.columns(2)

with left2:
    reg = f.groupby("Region", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    fig_reg = px.bar(
        reg.sort_values("Sales"),
        x="Sales",
        y="Region",
        orientation="h",
        color="Profit",
        color_continuous_scale="Teal",
        title="Regional Sales & Profit Performance",
    )
    st.plotly_chart(fig_reg, use_container_width=True)

with right2:
    fig_scatter = px.scatter(
        f,
        x="Discount",
        y="Profit",
        size="Sales",
        color="Category",
        hover_data=["Sub-Category", "Region", "Segment", "Ship Mode"],
        title="Discount vs Profit Relationship",
        opacity=0.65,
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# Product Drilldown
st.subheader("Product Drilldown")
sub = f.groupby(["Category", "Sub-Category"], as_index=False).agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Quantity=("Quantity", "sum"),
)
fig_tree = px.treemap(
    sub,
    path=["Category", "Sub-Category"],
    values="Sales",
    color="Profit",
    color_continuous_scale="RdYlGn",
    title="Sales Mix & Profitability by Sub-Category",
)
st.plotly_chart(fig_tree, use_container_width=True)

# Filtered Data & Download
st.subheader("Filtered Data")
st.caption("Download the records matching the active sidebar filters.")
st.download_button(
    "⬇️ Download filtered CSV",
    f.to_csv(index=False).encode("utf-8-sig"),
    "filtered_superstore_data.csv",
    "text/csv",
)

with st.expander("Preview filtered records"):
    st.dataframe(f.head(100), use_container_width=True)

st.caption("Source: public Sample Superstore educational dataset. Currency values are shown in USD as represented by the source dataset.")
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Retail Pulse | Sales Intelligence", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp{background:#0b1220;color:#e5e7eb}
[data-testid="stSidebar"]{background:#111c30}
.block-container{padding-top:2rem;padding-bottom:2rem}
h1,h2,h3{color:#f8fafc}
[data-testid="stMetric"]{background:#142238;border:1px solid #263a56;padding:16px;border-radius:14px}
div[data-testid="stMetricValue"]{color:#60a5fa}
.stButton>button,.stDownloadButton>button{border-radius:9px}
</style>
""", unsafe_allow_html=True)

BASE = Path(__file__).parent
df = pd.read_csv(BASE / "data" / "retail_sales.csv", parse_dates=["date"])
st.title("📊 Retail Pulse")
st.caption("Sales intelligence dashboard | Python • Pandas • Plotly • Streamlit | Sample synthetic data")

with st.sidebar:
    st.header("Dashboard filters")
    min_date, max_date = df.date.min().date(), df.date.max().date()
    date_range = st.date_input("Date range", (min_date, max_date), min_value=min_date, max_value=max_date)
    regions = st.multiselect("Region", sorted(df.region.unique()), default=sorted(df.region.unique()))
    categories = st.multiselect("Category", sorted(df.category.unique()), default=sorted(df.category.unique()))
    st.divider()
    st.caption("Choose filters to update every chart and KPI.")

if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
else:
    start, end = min_date, max_date
view = df[(df.date.dt.date >= start) & (df.date.dt.date <= end) &
          df.region.isin(regions) & df.category.isin(categories)].copy()
if view.empty:
    st.warning("No transactions match these filters. Please widen your selection.")
    st.stop()

revenue = view.revenue.sum()
orders = len(view)
units = view.units.sum()
avg_order = revenue / orders if orders else 0
previous = df[(df.date.dt.date < start) & (df.date.dt.date <= end) &
              df.region.isin(regions) & df.category.isin(categories)]
growth = ((revenue - previous.revenue.sum()) / previous.revenue.sum() * 100) if previous.revenue.sum() else None

k1,k2,k3,k4 = st.columns(4)
k1.metric("Total revenue", f"₹{revenue:,.0f}", f"{growth:.1f}% vs earlier data" if growth is not None else None)
k2.metric("Units sold", f"{units:,}")
k3.metric("Transactions", f"{orders:,}")
k4.metric("Average transaction", f"₹{avg_order:,.0f}")
st.divider()

monthly = view.assign(month=view.date.dt.to_period("M").astype(str)).groupby("month",as_index=False).revenue.sum()
by_cat = view.groupby("category",as_index=False).revenue.sum().sort_values("revenue",ascending=False)
by_region = view.groupby("region",as_index=False).revenue.sum().sort_values("revenue",ascending=False)
left,right = st.columns([1.55,1])
with left:
    st.subheader("Revenue trend")
    fig = px.area(monthly,x="month",y="revenue",markers=True,template="plotly_dark",
                  color_discrete_sequence=["#60a5fa"])
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",xaxis_title="",yaxis_title="Revenue (₹)")
    st.plotly_chart(fig,use_container_width=True)
with right:
    st.subheader("Revenue by category")
    fig = px.pie(by_cat,names="category",values="revenue",hole=.58,template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",legend_title="")
    st.plotly_chart(fig,use_container_width=True)

left,right = st.columns(2)
with left:
    st.subheader("Regional performance")
    fig = px.bar(by_region,x="region",y="revenue",text_auto=".2s",template="plotly_dark",
                 color="revenue",color_continuous_scale="Blues")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",coloraxis_showscale=False)
    st.plotly_chart(fig,use_container_width=True)
with right:
    st.subheader("Top products")
    top = view.groupby("product",as_index=False).agg(revenue=("revenue","sum"),units=("units","sum")).nlargest(8,"revenue")
    fig = px.bar(top.sort_values("revenue"),x="revenue",y="product",orientation="h",text_auto=".2s",
                 template="plotly_dark",color="revenue",color_continuous_scale="Teal")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",coloraxis_showscale=False)
    st.plotly_chart(fig,use_container_width=True)

st.subheader("Transaction explorer")
q = st.text_input("Search product or region", placeholder="e.g. Phone, West")
table = view.copy()
if q:
    table = table[table.product.str.contains(q,case=False,na=False) | table.region.str.contains(q,case=False,na=False)]
st.caption(f"Showing {len(table):,} of {len(view):,} filtered transactions")
st.dataframe(table.sort_values("date",ascending=False),use_container_width=True,hide_index=True)
st.download_button("⬇ Download filtered transactions",table.to_csv(index=False).encode("utf-8"),
                   "retail_filtered_data.csv","text/csv")
st.caption("Portfolio note: this project uses a synthetic sample dataset. Revenue patterns are for practice, not real business reporting.")

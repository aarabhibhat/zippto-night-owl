import plotly.express as px
import streamlit as st
import pandas as pd

# Dashboard page settings
st.set_page_config(
    page_title="Zippto Night Owl Dashboard",
    page_icon="🌙",
    layout="wide"
)

# Dashboard title
st.title("🌙 Zippto Night Owl")
st.subheader("Late-Night Orders: Are They Making or Losing Money?")

# Load cleaned dataset
@st.cache_data
def load_data():
    data = pd.read_csv("cleaned_orders.csv")
    data["created_at"] = pd.to_datetime(
        data["created_at"], utc=True
    ).dt.tz_convert("Asia/Kolkata")
    return data

orders = load_data()

# Load experiment assignment data
experiment = pd.read_csv(
    "1797833337810-zippto_night_owl_v1.1/experiment_assignment.csv"
)

# Load cost data
cost_sheet = pd.read_json(
    "1797833337810-zippto_night_owl_v1.1/cost_sheet.json",
    typ="series"
)

rider_cost = pd.read_csv(
    "1797833337810-zippto_night_owl_v1.1/cost_rider_by_hour.csv"
)

stores = pd.read_csv(
    "1797833337810-zippto_night_owl_v1.1/stores.csv"
)


# Business analysis starts here

# Launch date: 28 September 2026
launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# Consider delivered orders since launch
delivered = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at"] >= launch_date)
].copy()

# Separate night and day orders
night_orders = delivered[
    delivered["created_at"].dt.hour < 4
]

day_orders = delivered[
    delivered["created_at"].dt.hour >= 4
]

# Calculate business metrics
total_night_orders = len(night_orders)

night_order_share = (
    total_night_orders / len(delivered)
) * 100

night_aov = night_orders["gmv"].mean()
day_aov = day_orders["gmv"].mean()

# Refund rate calculation using original order time

refunds = orders[orders["status"] == "REFUNDED"].copy()

refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

originals = orders[orders["status"] == "DELIVERED"][
    ["order_id", "created_at"]
].copy()

refund_analysis = refunds.merge(
    originals,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original")
)

# Include refunds only for orders placed since launch
refund_analysis = refund_analysis[
    refund_analysis["created_at_original"] >= launch_date
].copy()

# Classify refunds as night or day using the original order time
refund_analysis["Order Type"] = refund_analysis[
    "created_at_original"
].dt.hour.apply(
    lambda hour: "Night" if hour < 4 else "Day"
)

night_gmv = night_orders["gmv"].sum()
day_gmv = day_orders["gmv"].sum()

night_refunded_gmv = abs(
    refund_analysis.loc[
        refund_analysis["Order Type"] == "Night", "gmv"
    ].sum()
)

day_refunded_gmv = abs(
    refund_analysis.loc[
        refund_analysis["Order Type"] == "Day", "gmv"
    ].sum()
)

night_refund_rate = night_refunded_gmv / night_gmv * 100
day_refund_rate = day_refunded_gmv / day_gmv * 100
# Contribution margin calculation

gross_margin = cost_sheet["gross_margin_on_goods"]
packaging_cost = cost_sheet["packaging_cost_per_order"]
night_store_cost = cost_sheet["night_store_cost_per_store_per_night_inr"]

# Calculate net revenue
delivered["net_revenue"] = (
    gross_margin * (delivered["gmv"] - delivered["discount"])
    + delivered["delivery_fee"]
)

# Add rider cost based on order hour
delivered["hour"] = delivered["created_at"].dt.hour

delivered = delivered.merge(
    rider_cost[["hour", "rider_cost_per_order"]],
    on="hour",
    how="left"
)

# Calculate contribution before fixed night store cost
delivered["contribution"] = (
    delivered["net_revenue"]
    - delivered["rider_cost_per_order"]
    - packaging_cost
)

# Separate night and day orders
night_margin = delivered[
    delivered["created_at"].dt.hour < 4
].copy()

day_margin = delivered[
    delivered["created_at"].dt.hour >= 4
].copy()

# Calculate total night store cost
night_enabled_stores = stores[
    stores["night_enabled"].astype(str).str.upper() == "TRUE"
]

calendar_nights = 56

total_night_store_cost = (
    len(night_enabled_stores) * calendar_nights * night_store_cost
)

# Contribution margin per order
# Include refund impact using original order dates

night_refund_impact = gross_margin * refund_analysis.loc[
    refund_analysis["Order Type"] == "Night", "gmv"
].sum()

day_refund_impact = gross_margin * refund_analysis.loc[
    refund_analysis["Order Type"] == "Day", "gmv"
].sum()

# Final contribution margin per order
night_contribution = (
    night_margin["contribution"].sum()
    + night_refund_impact
    - total_night_store_cost
) / len(night_margin)

day_contribution = (
    day_margin["contribution"].sum()
    + day_refund_impact
) / len(day_margin)

# Night contribution margin by city

# Match refunds to their original orders to get the correct city
originals_city = orders[
    orders["status"] == "DELIVERED"
][["order_id", "created_at", "city"]].copy()

refund_city_analysis = refunds.merge(
    originals_city,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original")
)

# Keep refunds for orders placed since launch
refund_city_analysis = refund_city_analysis[
    refund_city_analysis["created_at_original"] >= launch_date
].copy()

# Calculate refund impact for each city
refund_city_analysis["refund_impact"] = (
    gross_margin * refund_city_analysis["gmv"]
)

# Calculate night contribution before fixed store cost
city_night_summary = night_margin.groupby("city").agg(
    delivered_orders=("order_id", "count"),
    contribution=("contribution", "sum")
).reset_index()

city_refunds = (
    refund_city_analysis[
        refund_city_analysis["created_at_original"].dt.hour < 4
    ]
    .groupby("city_original")["refund_impact"]
    .sum()
    .reset_index()
    .rename(columns={"city_original": "city"})
)

city_night_summary = city_night_summary.merge(
    city_refunds,
    on="city",
    how="left"
)

city_night_summary["refund_impact"] = (
    city_night_summary["refund_impact"].fillna(0)
)

# Calculate fixed night store cost for each city
city_store_counts = (
    night_enabled_stores.groupby("city")["store_id"]
    .nunique()
    .reset_index(name="night_enabled_stores")
)

city_night_summary = city_night_summary.merge(
    city_store_counts,
    on="city",
    how="left"
)

city_night_summary["night_store_cost"] = (
    city_night_summary["night_enabled_stores"]
    * calendar_nights
    * night_store_cost
)

# Final contribution margin per night order
city_night_summary["margin_per_order"] = (
    city_night_summary["contribution"]
    + city_night_summary["refund_impact"]
    - city_night_summary["night_store_cost"]
) / city_night_summary["delivered_orders"]

st.write("### Night Contribution Margin by City")

st.dataframe(
    city_night_summary[
        ["city", "delivered_orders", "night_store_cost", "margin_per_order"]
    ].round(2)
)



# Experiment analysis

# Count assigned users in each group
group_users = experiment.groupby("experiment_group")["customer_id"].nunique()

free_users = group_users["free_delivery"]
control_users = group_users["control"]

# Count night orders made by each group
night_experiment = night_orders.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

free_night_orders = len(
    night_experiment[night_experiment["experiment_group"] == "free_delivery"]
)

control_night_orders = len(
    night_experiment[night_experiment["experiment_group"] == "control"]
)

# Night orders per assigned user
free_orders_per_user = free_night_orders / free_users
control_orders_per_user = control_night_orders / control_users

# Percentage lift
experiment_lift = (
    (free_orders_per_user - control_orders_per_user)
    / control_orders_per_user
) * 100


# Display basic information
st.success("Cleaned dataset loaded successfully!")

st.write("### Dataset Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Rows", f"{len(orders):,}")
col2.metric("Total Cities", orders["city"].nunique())
col3.metric("Delivered Orders", f"{(orders['status'] == 'DELIVERED').sum():,}")


# Business KPI Dashboard

st.write("## 🌙 Night Business Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Night Orders",
    f"{total_night_orders:,}"
)

col2.metric(
    "Night Order Share",
    f"{night_order_share:.2f}%"
)

col3.metric(
    "Night AOV",
    f"₹{night_aov:.2f}"
)

col4.metric(
    "Day AOV",
    f"₹{day_aov:.2f}"
)


# Night vs Day orders by city

st.write("## 📊 Night vs Day Orders by City")

# Create a copy of delivered orders
# Interactive city filter

st.write("## 🔎 Explore City Performance")

selected_city = st.selectbox(
    "Select a City",
    ["All Cities"] + sorted(delivered["city"].unique().tolist())
)

if selected_city == "All Cities":
    filtered_orders = delivered.copy()
else:
    filtered_orders = delivered[
        delivered["city"] == selected_city
    ].copy()

st.write("Orders in selected city:", len(filtered_orders))

# Use filtered data for the chart
city_orders = filtered_orders.copy()

# Classify orders as Night or Day
city_orders["Order Type"] = city_orders["created_at"].dt.hour.apply(
    lambda hour: "Night" if hour < 4 else "Day"
)

# Count orders by city and order type
city_order_summary = (
    city_orders.groupby(["city", "Order Type"])
    .size()
    .reset_index(name="Total Orders")
)

# Create interactive bar chart
fig = px.bar(
    city_order_summary,
    x="city",
    y="Total Orders",
    color="Order Type",
    barmode="group",
    title="Night vs Day Orders Across Cities",
    labels={
        "city": "City",
        "Total Orders": "Number of Orders"
    }
)

st.plotly_chart(fig, use_container_width=True)



# Night Contribution Margin by City

st.write("## 💰 Night Contribution Margin by City")

city_margin_data = city_night_summary.rename(
    columns={
        "city": "City",
        "margin_per_order": "Contribution Margin"
    }
)[["City", "Contribution Margin"]]

fig_margin = px.bar(
    city_margin_data,
    x="Contribution Margin",
    y="City",
    orientation="h",
    title="Night Contribution Margin per Order",
    text="Contribution Margin",
    labels={
        "Contribution Margin": "Margin per Order (₹)"
    }
)

fig_margin.update_traces(texttemplate="₹%{text:.2f}", textposition="outside")
fig_margin.update_layout(xaxis=dict(range=[-65, 5]))

st.plotly_chart(fig_margin, use_container_width=True)



# Night vs Day Contribution Margin

st.write("## 📉 Night vs Day Profitability")

profit_data = pd.DataFrame({
    "Order Type": ["Night", "Day"],
    "Contribution Margin": [
        night_contribution,
        day_contribution
    ]
})

fig_profit = px.bar(
    profit_data,
    x="Order Type",
    y="Contribution Margin",
    color="Order Type",
    text="Contribution Margin",
    title="Contribution Margin per Order: Night vs Day"
)

fig_profit.update_traces(
    texttemplate="₹%{text:.2f}",
    textposition="outside"
)

st.plotly_chart(fig_profit, use_container_width=True)


# Night vs Day Refund Rate

st.write("## 🔄 Refund Rate: Night vs Day")

refund_data = pd.DataFrame({
    "Order Type": ["Night", "Day"],
    "Refund Rate": [night_refund_rate, day_refund_rate]
})

fig_refund = px.bar(
    refund_data,
    x="Order Type",
    y="Refund Rate",
    color="Order Type",
    text="Refund Rate",
    title="Refund Rate Comparison"
)

fig_refund.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig_refund.update_layout(
    yaxis_title="Refund Rate (%)"
)

st.plotly_chart(fig_refund, use_container_width=True)


# Free Delivery Experiment Analysis

st.write("## 🧪 Free Delivery Experiment Impact")

experiment_data = pd.DataFrame({
    "Experiment Group": ["Free Delivery", "Control"],
    "Night Orders per User": [
        free_orders_per_user,
        control_orders_per_user
    ]
})

fig_experiment = px.bar(
    experiment_data,
    x="Experiment Group",
    y="Night Orders per User",
    color="Experiment Group",
    text="Night Orders per User",
    title="Night Orders per Assigned User"
)

fig_experiment.update_traces(
    texttemplate="%{text:.4f}",
    textposition="outside"
)

fig_experiment.update_layout(
    yaxis_title="Night Orders per Assigned User"
)

st.plotly_chart(fig_experiment, use_container_width=True)

st.metric(
    "Free Delivery Lift",
     f"{experiment_lift:.2f}%",
    help="Percentage increase in night orders per assigned user compared with control."
)


# Business Insights
st.write("## 💡 Key Business Insights")

# Calculate night repeat rate
night_customer_orders = night_orders.groupby("customer_id").size()

total_night_customers = len(night_customer_orders)

repeat_night_customers = (
    night_customer_orders[night_customer_orders >= 2].count()
)

night_repeat_rate = (
    repeat_night_customers / total_night_customers
) * 100

# Find the city with the worst night contribution margin
worst_city = city_night_summary.loc[
    city_night_summary["margin_per_order"].idxmin()
]

# Insight 1: Night vs Day profitability
st.warning(
    f"Night orders are losing ₹{abs(night_contribution):.2f} per order, "
    f"while day orders earn ₹{day_contribution:.2f} per order."
)

# Insight 2: Worst-performing city
st.info(
    f"{worst_city['city']} has the worst night contribution margin "
    f"at -₹{abs(worst_city['margin_per_order']):.2f} per order."
)

# Insight 3: Repeat customers
st.info(
    f"Night customers show a repeat rate of {night_repeat_rate:.2f}%, "
    "indicating strong repeat usage."
)

# Insight 4: Refund rate
st.warning(
    f"Night refund rate is {night_refund_rate:.2f}%, "
    f"compared with {day_refund_rate:.2f}% during the day."
)

# Insight 5: Experiment result
st.success(
    f"Free delivery is associated with a {experiment_lift:.2f}% increase "
    "in night orders per assigned user compared with control."
)


# Display sample data
st.write("### Sample Data")
st.dataframe(orders.head(10), use_container_width=True)

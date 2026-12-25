
import pandas as pd
import os

# Dataset folder
DATA_PATH = "1797833337810-zippto_night_owl_v1.1"


# STEP 1: Load original dataset

orders = pd.read_csv(os.path.join(DATA_PATH, "orders.csv"))

print("Original dataset shape:")
print(orders.shape)

print("\nFirst 5 rows:")
print(orders.head())

print("\nMissing values:")
print(orders.isnull().sum())

print("\nExact duplicate rows:")
print(orders.duplicated().sum())

print("\nDuplicate order IDs:")
print(orders["order_id"].duplicated().sum())

print("\nOriginal city names:")
print(orders["city"].unique())

print("\nOrder statuses:")
print(orders["status"].value_counts())


# STEP 2: Remove exact duplicate rows

exact_duplicates = orders.duplicated().sum()

orders = orders.drop_duplicates()

print("\nExact duplicate rows removed:", exact_duplicates)
print("Shape after removing exact duplicates:", orders.shape)


# STEP 3: Standardize city names

orders["city"] = orders["city"].str.strip().str.lower()

city_mapping = {
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "bengaluru": "Bengaluru",
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyd": "Hyderabad",
    "hyderabad": "Hyderabad"
}

orders["city"] = orders["city"].map(city_mapping)

print("\nStandardized cities:")
print(orders["city"].value_counts())


# STEP 4: Handle missing promo codes

orders["promo_code"] = orders["promo_code"].fillna("NO_PROMO")




# STEP 5: Convert all timestamps to IST

# Keep original timestamps

# Function to convert timestamps
def convert_timestamp(row):

    timestamp = pd.Timestamp(row["created_at"])

    if row["source_system"] == "app":

        # App timestamps without timezone are assumed to be IST
        if timestamp.tzinfo is None:
            timestamp = timestamp.tz_localize("Asia/Kolkata")

    elif row["source_system"] == "legacy_pos":

        # Legacy POS timestamps without timezone are assumed to be UTC
        if timestamp.tzinfo is None:
            timestamp = timestamp.tz_localize("UTC")

    # Convert timestamp to IST
    return timestamp.tz_convert("Asia/Kolkata")


# Apply conversion using original timestamps
orders["created_at"] = orders.apply(
    lambda row: convert_timestamp(row),
    axis=1
)

# Check results
print("\nTimestamp data type:")
print(orders["created_at"].dtype)

print("\nTimestamp examples:")
print(orders[["created_at", "source_system"]].head(10))

print("\nMissing timestamps:")
print(orders["created_at"].isnull().sum())


# STEP 6: Check repeated order IDs

duplicate_orders = orders[
    orders.duplicated(subset="order_id", keep=False)
]

print("\nRepeated unique order IDs:")
print(duplicate_orders["order_id"].nunique())

# Check differences in important business fields
columns_to_check = [
    "customer_id",
    "store_id",
    "rider_id",
    "city",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "is_test",
    "created_at"
]

variation = duplicate_orders.groupby("order_id")[columns_to_check].nunique()

conflicting_orders = variation[
    (variation > 1).any(axis=1)
]

print("\nOrders with conflicting business information:")
print(len(conflicting_orders))

if len(conflicting_orders) > 0:
    sample_id = conflicting_orders.index[0]

    print("\nExample of a repeated order:")
    print(
        duplicate_orders[
            duplicate_orders["order_id"] == sample_id
        ].to_string(index=False)
    )

# Check how many repeated order IDs come from multiple sources

source_check = duplicate_orders.groupby("order_id")["source_system"].nunique()

print("\nRepeated orders appearing in multiple source systems:")
print((source_check > 1).sum())

print("\nRepeated order source combinations:")
print(duplicate_orders.groupby("source_system").size())

# STEP 7: Check missing values after cleaning

print("\nMissing values after cleaning:")
print(orders.isnull().sum())


# STEP 8: Check timestamp conversion

print("\nTimestamp examples after conversion:")
print(orders[["created_at", "source_system"]].head(10))


# STEP 9: Check repeated order statuses

status_check = duplicate_orders.groupby("order_id")["status"].nunique()

print("\nRepeated order IDs with different statuses:")
print(status_check[status_check > 1].head(20))

# STEP 10: Investigate repeated order IDs before removing them

duplicate_orders = orders[
    orders.duplicated(subset="order_id", keep=False)
].copy()

# Compare all columns except source_system
# because the same order can be recorded by two systems

columns_to_compare = [
    column for column in orders.columns
    if column not in ["order_id", "source_system"]
]

variation_all = duplicate_orders.groupby("order_id")[
    columns_to_compare
].nunique()

conflicting_all = variation_all[
    (variation_all > 1).any(axis=1)
]

print("\nRepeated order IDs:", duplicate_orders["order_id"].nunique())

print("Repeated rows:", len(duplicate_orders))

print("Orders with differences in business information:", len(conflicting_all))

if len(conflicting_all) > 0:

    sample_id = conflicting_all.index[0]

    print("\nExample of conflicting order:")
    print(
        duplicate_orders[
            duplicate_orders["order_id"] == sample_id
        ].to_string(index=False)
    )

else:
    print("\nAll repeated orders have identical business information.")


# STEP 11: Remove repeated order IDs

# Count repeated rows before removal
repeated_rows = orders["order_id"].duplicated().sum()

print("\nRepeated order rows before removal:", repeated_rows)

# Keep only one row for each order ID
orders = orders.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

print("Repeated order rows removed:", repeated_rows)

print("Dataset shape after removing repeated order IDs:")
print(orders.shape)

# Verify that no repeated order IDs remain
print("\nRemaining duplicate order IDs:")
print(orders["order_id"].duplicated().sum())

# STEP 12: Remove test orders

# Count test orders before removal
test_orders_count = orders["is_test"].sum()

print("\nTest orders before removal:", test_orders_count)

# Keep only non-test orders
orders = orders[orders["is_test"] == False].copy()

print("Test orders removed:", test_orders_count)

print("Dataset shape after removing test orders:")
print(orders.shape)

# Verify
print("\nRemaining test orders:")
print(orders["is_test"].sum())

# STEP 13: Final validation

print("\nFinal dataset shape:")
print(orders.shape)

print("\nOrder status counts:")
print(orders["status"].value_counts())

print("\nMissing delivery times by status:")
print(
    orders.groupby("status")["delivered_minutes"]
    .apply(lambda x: x.isnull().sum())
)

print("\nDuplicate order IDs:")
print(orders["order_id"].duplicated().sum())

print("\nTest orders:")
print(orders["is_test"].sum())

# STEP 14: Save cleaned dataset

orders.to_csv("cleaned_orders.csv", index=False)

print("\nCleaned dataset saved successfully as cleaned_orders.csv")

# Q1: Total delivered orders after cleaning

delivered_orders = orders[
    orders["status"] == "DELIVERED"
].copy()

total_delivered_orders = len(delivered_orders)

print("\nQ1: Total delivered orders after cleaning:")
print(total_delivered_orders)


# Inspect refunded orders for Q2
print("\nSample refunded records:")
print(
    orders[orders["status"] == "REFUNDED"][
        ["order_id", "customer_id", "city", "created_at", "gmv", "status"]
    ].head(10)
)


# Check refund records against their original orders

refunds = orders[orders["status"] == "REFUNDED"].copy()

# Remove -R from refund order IDs to get the original order ID
refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

# Find the original delivered orders
original_orders = orders[orders["status"] == "DELIVERED"].copy()

refund_check = refunds.merge(
    original_orders[
        ["order_id", "created_at", "city", "gmv"]
    ],
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original")
)

print("\nRefund linking check:")
print("Total refund records:", len(refunds))
print("Refunds linked to original orders:", refund_check["order_id_original"].notna().sum())
print("Refunds without matching original orders:", refund_check["order_id_original"].isna().sum())

print("\nSample refund and original order details:")
print(
    refund_check[
        [
            "order_id_refund",
            "order_id_original",
            "gmv_refund",
            "gmv_original",
            "created_at_original",
            "city_original"
        ]
    ].head(10)
)



# Q2: Net GMV by city since launch

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# 1. Select delivered orders placed since launch
delivered_since_launch = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at"] >= launch_date)
].copy()

# 2. Select refunds whose original orders were placed since launch
refunds_since_launch = refund_check[
    refund_check["created_at_original"] >= launch_date
].copy()

# 3. Calculate delivered GMV by city
city_gmv = delivered_since_launch.groupby("city")["gmv"].sum()

# 4. Calculate refund amounts by the original order's city
city_refunds = refunds_since_launch.groupby("city_original")[
    "gmv_refund"
].sum()

# 5. Combine both amounts
net_gmv = city_gmv.add(city_refunds, fill_value=0)

# 6. Display cities from highest to lowest net GMV
q2_result = net_gmv.sort_values(ascending=False).reset_index()

q2_result.columns = ["City", "Net GMV (INR)"]

print("\nQ2: Net GMV by city since launch:")
print(q2_result.to_string(index=False))



# Q3: Percentage of orders placed at night since launch

# Select delivered orders since launch
all_orders_since_launch = delivered_since_launch.copy()

# Identify night orders (00:00 to before 04:00 IST)
night_orders = all_orders_since_launch[
    all_orders_since_launch["created_at"].dt.hour < 4
]

# Count total and night orders
total_orders = len(all_orders_since_launch)
total_night_orders = len(night_orders)

# Calculate percentage
night_order_share = (total_night_orders / total_orders) * 100

print("\nQ3: Night order analysis")
print("Total delivered orders since launch:", total_orders)
print("Total night orders:", total_night_orders)
print("Night order share:", round(night_order_share, 2), "%")



# Q4: Average Order Value (AOV) - Night vs Day

# Separate day orders
day_orders = all_orders_since_launch[
    all_orders_since_launch["created_at"].dt.hour >= 4
]

# Calculate AOV
night_aov = night_orders["gmv"].sum() / len(night_orders)
day_aov = day_orders["gmv"].sum() / len(day_orders)

print("\nQ4: Average Order Value")
print("Night AOV: ₹", round(night_aov, 2))
print("Day AOV: ₹", round(day_aov, 2))



# Q5: On-time delivery percentage - Night vs Day

# Count on-time night orders
night_on_time = (
    night_orders["delivered_minutes"] <= night_orders["promised_minutes"]
).sum()

# Count on-time day orders
day_on_time = (
    day_orders["delivered_minutes"] <= day_orders["promised_minutes"]
).sum()

# Calculate percentages
night_on_time_pct = (night_on_time / len(night_orders)) * 100
day_on_time_pct = (day_on_time / len(day_orders)) * 100

print("\nQ5: On-time delivery performance")
print("Night on-time deliveries:", round(night_on_time_pct, 2), "%")
print("Day on-time deliveries:", round(day_on_time_pct, 2), "%")



# Q6: Inspect cost and store data

costs = pd.read_csv(os.path.join(DATA_PATH, "cost_rider_by_hour.csv"))
stores = pd.read_csv(os.path.join(DATA_PATH, "stores.csv"))

print("\nRider cost data:")
print(costs.head())
print("\nRider cost columns:")
print(costs.columns.tolist())

print("\nStore data:")
print(stores.head())
print("\nStore columns:")
print(stores.columns.tolist())

print("\nCost sheet:")
import json

with open(os.path.join(DATA_PATH, "cost_sheet.json"), "r") as file:
    cost_sheet = json.load(file)

print(cost_sheet)



# Check the period covered by the dataset

print("\nDataset date range:")
print("First date:", orders["created_at"].min().date())
print("Last date:", orders["created_at"].max().date())

# Count calendar nights from launch until the last dataset date
last_date = orders["created_at"].max().date()
number_of_nights = (last_date - launch_date.date()).days + 1

# Count stores that operate at night
night_enabled_stores = stores[stores["night_enabled"] == True]

print("\nNight store information:")
print("Night-enabled stores:", len(night_enabled_stores))
print("Calendar nights since launch:", number_of_nights)
print(
    "Total night store operating cost: ₹",
    len(night_enabled_stores) * number_of_nights * 2300
)



# Q6: Contribution margin per order - Night vs Day


# Q6: Final contribution margin analysis (including refunds)

# 1. Load cost information
import json

with open(os.path.join(DATA_PATH, "cost_sheet.json"), "r") as file:
    cost_sheet = json.load(file)

gross_margin = cost_sheet["gross_margin_on_goods"]
packaging_cost = cost_sheet["packaging_cost_per_order"]
night_store_cost = cost_sheet["night_store_cost_per_store_per_night_inr"]

# 2. Select delivered orders since launch
launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

delivered_q6 = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at"] >= launch_date)
].copy()

# 3. Calculate net revenue from delivered orders
delivered_q6["net_revenue"] = (
    gross_margin * (delivered_q6["gmv"] - delivered_q6["discount"])
    + delivered_q6["delivery_fee"]
)

# 4. Calculate order hour and rider cost
delivered_q6["hour"] = delivered_q6["created_at"].dt.hour

costs = pd.read_csv(os.path.join(DATA_PATH, "cost_rider_by_hour.csv"))

delivered_q6 = delivered_q6.merge(
    costs, on="hour", how="left"
)

# 5. Separate night and day orders
night_q6 = delivered_q6[delivered_q6["hour"] < 4].copy()
day_q6 = delivered_q6[delivered_q6["hour"] >= 4].copy()

# 6. Link refunds to their original delivered orders
refunds_q6 = orders[orders["status"] == "REFUNDED"].copy()

refunds_q6["original_order_id"] = (
    refunds_q6["order_id"].str.replace(r"-R$", "", regex=True)
)

# Match refunds against ALL original delivered orders
originals_q6 = orders[
    orders["status"] == "DELIVERED"
][["order_id", "created_at"]].copy()

refunds_q6 = refunds_q6.merge(
    originals_q6,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    validate="many_to_one"
)

# Check that every refund has a matching original order
print("Unmatched refunds:", refunds_q6["created_at_original"].isna().sum())

# 7. Keep refunds belonging to orders since launch
refunds_q6 = refunds_q6[
    refunds_q6["created_at_original"] >= launch_date
].copy()

# Attribute refunds using the ORIGINAL order's hour
refunds_q6["hour"] = refunds_q6["created_at_original"].dt.hour

# Calculate the negative revenue impact of refunds
refunds_q6["refund_revenue_impact"] = (
    gross_margin * (refunds_q6["gmv"] - refunds_q6["discount"])
    + refunds_q6["delivery_fee"]
)

night_refunds = refunds_q6[refunds_q6["hour"] < 4]
day_refunds = refunds_q6[refunds_q6["hour"] >= 4]

# 8. Calculate contribution margin before fixed night-store costs
night_contribution = (
    night_q6["net_revenue"].sum()
    + night_refunds["refund_revenue_impact"].sum()
    - night_q6["rider_cost_per_order"].sum()
    - len(night_q6) * packaging_cost
)

day_contribution = (
    day_q6["net_revenue"].sum()
    + day_refunds["refund_revenue_impact"].sum()
    - day_q6["rider_cost_per_order"].sum()
    - len(day_q6) * packaging_cost
)

# 9. Calculate total fixed night-store operating cost
last_date = orders["created_at"].max().date()
calendar_nights = (
    last_date - launch_date.date()
).days + 1

total_night_store_cost = (
    stores["night_enabled"].sum()
    * calendar_nights
    * night_store_cost
)

# Deduct fixed night-store cost
night_contribution -= total_night_store_cost

# 10. Calculate contribution margin per delivered order
night_cm_per_order = night_contribution / len(night_q6)
day_cm_per_order = day_contribution / len(day_q6)

# 11. Display results
print("\nQ6: Contribution margin analysis including refunds")
print("Night delivered orders:", len(night_q6))
print("Day delivered orders:", len(day_q6))
print("Night refunds:", len(night_refunds))
print("Day refunds:", len(day_refunds))
print("Total night store cost: ₹", total_night_store_cost)

print("\nNight contribution margin per order: ₹", round(night_cm_per_order, 2))
print("Day contribution margin per order: ₹", round(day_cm_per_order, 2))



# Q7: City-wise night contribution margin per order

# 1. Select night orders and calculate contribution before store costs
night_city = night_q6.copy()

# 2. Link refunds to their original orders, including city
originals_q7 = orders[
    orders["status"] == "DELIVERED"
][["order_id", "city", "created_at"]].copy()

refunds_q7 = orders[
    orders["status"] == "REFUNDED"
].copy()

refunds_q7["original_order_id"] = (
    refunds_q7["order_id"].str.replace(r"-R$", "", regex=True)
)

refunds_q7 = refunds_q7.merge(
    originals_q7,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    validate="many_to_one"
)

# 3. Keep refunds for original night orders since launch
refunds_q7 = refunds_q7[
    (refunds_q7["created_at_original"] >= launch_date) &
    (refunds_q7["created_at_original"].dt.hour < 4)
].copy()

# 4. Calculate refund revenue impact
refunds_q7["refund_revenue_impact"] = (
    gross_margin * (refunds_q7["gmv"] - refunds_q7["discount"])
    + refunds_q7["delivery_fee"]
)

# 5. Calculate delivered-order contribution by city
night_city["contribution"] = (
    night_city["net_revenue"]
    - night_city["rider_cost_per_order"]
    - packaging_cost
)

city_contribution = night_city.groupby("city").agg(
    delivered_orders=("order_id", "count"),
    contribution=("contribution", "sum")
)

# 6. Add refund impact by original order city
city_refund_impact = refunds_q7.groupby("city_original")[
    "refund_revenue_impact"
].sum()

city_contribution["contribution"] += city_refund_impact.reindex(
    city_contribution.index
).fillna(0)

# 7. Calculate fixed night-store cost for each city
night_stores_by_city = (
    stores[stores["night_enabled"] == True]
    .groupby("city")
    .size()
)

city_contribution["night_store_cost"] = (
    night_stores_by_city.reindex(city_contribution.index)
    .fillna(0)
    * calendar_nights
    * night_store_cost
)

# 8. Deduct store costs and calculate margin per order
city_contribution["contribution"] -= (
    city_contribution["night_store_cost"]
)

city_contribution["margin_per_order"] = (
    city_contribution["contribution"]
    / city_contribution["delivered_orders"]
)

# 9. Display results from worst to best
q7_result = city_contribution.sort_values(
    "margin_per_order"
)

print("\nQ7: Night contribution margin by city")
print(q7_result.round(2))

print("\nCity with the most negative contribution margin:")
print(q7_result["margin_per_order"].idxmin())



# Q8: Night customer repeat rate

# 1. Count night orders placed by each customer
night_customer_orders = night_q6.groupby("customer_id").size()

# 2. Count customers who placed at least one night order
total_night_customers = len(night_customer_orders)

# 3. Count customers who placed two or more night orders
repeat_night_customers = (
    night_customer_orders >= 2
).sum()

# 4. Calculate repeat rate
night_repeat_rate = (
    repeat_night_customers / total_night_customers
) * 100

# 5. Display results
print("\nQ8: Night customer repeat rate")
print("Total night customers:", total_night_customers)
print("Repeat night customers:", repeat_night_customers)
print("Night repeat rate:", round(night_repeat_rate, 2), "%")


# Q9: Refund rate - Night vs Day

# GMV from delivered orders
night_gmv = night_q6["gmv"].sum()
day_gmv = day_q6["gmv"].sum()

# Refunded GMV (refund values are negative)
night_refunded_gmv = abs(night_refunds["gmv"].sum())
day_refunded_gmv = abs(day_refunds["gmv"].sum())

# Calculate refund rates
night_refund_rate = (night_refunded_gmv / night_gmv) * 100
day_refund_rate = (day_refunded_gmv / day_gmv) * 100

print("\nQ9: Refund rate - Night vs Day")
print("Night refunded GMV: ₹", round(night_refunded_gmv, 2))
print("Day refunded GMV: ₹", round(day_refunded_gmv, 2))
print("Night refund rate:", round(night_refund_rate, 2), "%")
print("Day refund rate:", round(day_refund_rate, 2), "%")


# Q10: Total duplicate order rows removed

total_duplicates_removed = 1133 + 2569

print("\nQ10: Duplicate order rows removed")
print("Exact duplicate rows removed:", 1133)
print("Repeated order ID rows removed:", 2569)
print("Total duplicate rows removed:", total_duplicates_removed)

# Q11: Inspect raw timestamp information

raw_orders = pd.read_csv(
    os.path.join(DATA_PATH, "orders.csv")
)

print("\nQ11: Raw timestamp analysis")

print("\nRows by source system:")
print(raw_orders["source_system"].value_counts())

print("\nSample raw timestamps by source system:")

for source in raw_orders["source_system"].unique():
    print("\n", source)
    print(
        raw_orders.loc[
            raw_orders["source_system"] == source,
            "created_at"
        ].head()
    )


# Q12: Inspect experiment assignment data


# Q12: Experiment assignment analysis

experiment = pd.read_csv(
    os.path.join(DATA_PATH, "experiment_assignment.csv")
)

print("\nQ12: Experiment assignment analysis")

print("\nGroup counts:")
print(experiment["experiment_group"].value_counts())

print("\nTotal assigned customers:")
print(experiment["customer_id"].nunique())

print("\nDuplicate customer assignments:")
print(experiment["customer_id"].duplicated().sum())



# Q12: Free delivery experiment analysis

# Merge night orders with experiment assignments
experiment_orders = night_q6.merge(
    experiment,
    on="customer_id",
    how="inner"
)

# Count night orders in each group
night_order_counts = (
    experiment_orders.groupby("experiment_group")
    .size()
)

# Count all assigned customers in each group
assigned_users = (
    experiment.groupby("experiment_group")["customer_id"]
    .nunique()
)

# Calculate night orders per assigned user
free_delivery_rate = (
    night_order_counts["free_delivery"]
    / assigned_users["free_delivery"]
)

control_rate = (
    night_order_counts["control"]
    / assigned_users["control"]
)

# Calculate percentage lift
percentage_lift = (
    (free_delivery_rate - control_rate) / control_rate
) * 100

print("\nQ12: Free delivery experiment results")

print("Free delivery night orders:",
      night_order_counts["free_delivery"])

print("Control night orders:",
      night_order_counts["control"])

print("Free delivery assigned users:",
      assigned_users["free_delivery"])

print("Control assigned users:",
      assigned_users["control"])

print("Night orders per free delivery user:",
      round(free_delivery_rate, 4))

print("Night orders per control user:",
      round(control_rate, 4))

print("Percentage lift:",
      round(percentage_lift, 2), "%")

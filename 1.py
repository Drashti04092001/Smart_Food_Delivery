import pandas as pd
import numpy as np

# ===============================
# PART 1: LOAD & INSPECT DATA
# ===============================
df = pd.read_csv("food_delivery_orders.csv")

print(df.head(10))
print("Shape:", df.shape)
print("\nData Types:\n", df.dtypes)
print("\nDescribe:\n", df.describe(include="all"))

# ===============================
# PART 1.2 DATA QUALITY CHECK
# ===============================
missing = df.isnull().sum()
print("\nMissing Values:\n", missing)
print("\nMissing %:\n", missing / len(df) * 100)

# ===============================
# PART 1.3 NUMERIC STANDARDIZATION
# ===============================
numeric_cols = [
    "Price",
    "Quantity",
    "Rating",
    "Delivery_Time_Minutes",
    "Distance_km"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# ===============================
# PART 1.4 & 1.5 PRICE CLEANING
# ===============================
mean_price = df["Price"].mean()
df["Price"].fillna(mean_price, inplace=True)
df.loc[df["Price"] <= 0, "Price"] = mean_price

# ===============================
# PART 1.6 QUANTITY FIX
# ===============================
df["Quantity"].fillna(1, inplace=True)
df.loc[df["Quantity"] <= 0, "Quantity"] = 1
df["Quantity"] = df["Quantity"].astype(int)

# ===============================
# PART 1.7 RATING VALIDATION
# ===============================
median_rating = df["Rating"].median()
df["Rating"].fillna(median_rating, inplace=True)
df.loc[df["Rating"] < 0, "Rating"] = 0
df.loc[df["Rating"] > 5, "Rating"] = 5

# ===============================
# PART 1.8 DELIVERY TIME FIX
# ===============================
median_delivery = df["Delivery_Time_Minutes"].median()
df["Delivery_Time_Minutes"].fillna(median_delivery, inplace=True)

# ===============================
# PART 1.9 TEXT STANDARDIZATION
# ===============================
text_cols = ["Order_Status", "Payment_Method", "City", "Restaurant_Name"]

for col in text_cols:
    df[col] = df[col].astype(str).str.lower().str.strip()

# ===============================
# PART 1.10 FINAL VALIDATION
# ===============================
print("\nRemaining Missing Values:\n", df.isnull().sum())

# ===============================
# PART 2: REVENUE & COST MODEL
# ===============================
df["Total_Bill"] = df["Price"] * df["Quantity"]
df["Platform_Commission"] = df["Total_Bill"] * 0.20
df["Restaurant_Earnings"] = df["Total_Bill"] * 0.80

# Delivery Cost Logic
df["Delivery_Cost"] = np.where(
    df["Distance_km"] < 5, 20,
    np.where(df["Distance_KM"] <= 10, 40, 60)
)

df["Estimated_Profit"] = df["Platform_Commission"] - df["Delivery_Cost"]

# ===============================
# PART 2.6 BUSINESS VALIDATION
# ===============================
print("\nTotal Revenue:", df["Platform_Commission"].sum())
print("Total Delivery Cost:", df["Delivery_Cost"].sum())
print("Total Profit:", df["Estimated_Profit"].sum())
print("Average Profit per Order:", df["Estimated_Profit"].mean())

# ===============================
# PART 3: CUSTOMER ANALYTICS
# ===============================
customer_spend = df.groupby("Customer_ID")["Total_Bill"].sum().sort_values(ascending=False)

top_3_customers = customer_spend.head(3)
top_3_percent = top_3_customers.sum() / customer_spend.sum() * 100

order_count = df.groupby("Customer_ID").size()
frequent_customers = order_count[order_count > 3]

avg_rating_customer = df.groupby("Customer_ID")["Rating"].mean()
low_rating_customers = avg_rating_customer[avg_rating_customer < 3]

# Customer Segmentation
customer_segment = pd.cut(
    customer_spend,
    bins=[0, 2000, 5000, np.inf],
    labels=["Low-Value", "Regular", "Premium"]
)

customer_df = customer_spend.reset_index()
customer_df["Customer_Segment"] = customer_segment.values

df = df.merge(customer_df, on="Customer_ID", how="left")

# ===============================
# PART 4: RESTAURANT PERFORMANCE
# ===============================
restaurant_dashboard = df.groupby("Restaurant_Name").agg(
    Total_Revenue=("Total_Bill", "sum"),
    Total_Orders=("Order_ID", "count"),
    Average_Rating=("Rating", "mean"),
    Avg_Delivery_Time=("Delivery_Time_Minutes", "mean"),
    Total_Profit=("Estimated_Profit", "sum")
).reset_index()

# Performance Category
conditions = [
    (restaurant_dashboard["Average_Rating"] >= 4) &
    (restaurant_dashboard["Avg_Delivery_Time"] <= 30),
    (restaurant_dashboard["Total_Orders"] > restaurant_dashboard["Total_Orders"].median()),
]

choices = ["Star Performer", "Growth Potential"]
restaurant_dashboard["Category"] = np.select(
    conditions, choices, default="At Risk"
)

# ===============================
# PART 5: CITY-LEVEL ANALYSIS
# ===============================
city_dashboard = df.groupby("City").agg(
    Total_Revenue=("Total_Bill", "sum"),
    Total_Profit=("Estimated_Profit", "sum"),
    Total_Orders=("Order_ID", "count"),
    Avg_Delivery_Time=("Delivery_Time_Minutes", "mean")
).reset_index()

cancelled = df[df["Order_Status"] == "cancelled"]
cancel_rate = (
    cancelled.groupby("City").size() /
    df.groupby("City").size() * 100
).fillna(0)

city_dashboard["Cancellation_Rate"] = city_dashboard["City"].map(cancel_rate)
city_dashboard["Avg_Order_Value"] = city_dashboard["Total_Revenue"] / city_dashboard["Total_Orders"]

# ===============================
# PART 6: OPERATIONAL RISK
# ===============================
df["Risk_Category"] = "Low Risk"

df.loc[
    (df["Delivery_Time_Minutes"] > 60) &
    (df["Rating"] < 2) &
    (df["Estimated_Profit"] < 0),
    "Risk_Category"
] = "High Risk"

df.loc[
    ((df["Delivery_Time_Minutes"] > 60) & (df["Rating"] < 2)) |
    ((df["Rating"] < 2) & (df["Estimated_Profit"] < 0)) |
    ((df["Delivery_Time_Minutes"] > 60) & (df["Estimated_Profit"] < 0)),
    "Risk_Category"
] = "Medium Risk"

# ===============================
# FINAL DASHBOARD EXPORT
# ===============================
df.to_csv("dashboard.csv", index=False)
restaurant_dashboard.to_csv("restaurant_dashboard.csv", index=False)
city_dashboard.to_csv("city_dashboard.csv", index=False)

print("\n✅ DASHBOARD FILES CREATED SUCCESSFULLY")
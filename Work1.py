import pandas as pd
import numpy as np

df=pd.read_csv("food_delivery_orders.csv")
print(df)

#  FIRST 10 ROWS
# df.head(10)

#SHAPE
# print(df.shape)

#DATATYPE
# print(df.dtypes)

#describe()
# print(df.describe())

#missing values
missing_values=df.isnull().sum()
print(missing_values.sum())

# missing values in each column
print(missing_values)

# percentage of missing data per column
print(missing_values/len(df))

#data type inconsistencies
print(df.apply(lambda x:x.map(type).unique()))

#Convert Price column to numeric format using pd.to_numeric() with errors="coerce"

df["Price"]=pd.to_numeric(df["Price"],errors="coerce")
print(df["Price"])

#convert the quality column numeric

df["Quantity"]=pd.to_numeric(df["Quantity"],errors="coerce")

#convert rating to numeric

df["Rating"]=pd.to_numeric(df["Rating"],errors="coerce")
print(df["Rating"])

#convert delivery_time to formate
df["Delivery_Time_Minutes"]=pd.to_numeric(df["Delivery_Time_Minutes"],errors="coerce")
print(df["Delivery_Time_Minutes"])

#calculate the mean price

mean_price=df["Price"].mean()
print(mean_price)

#fill missing price with mean

df.fillna({"Price":mean_price},inplace=True)
print(df["Price"])

#fill negative value

df.loc[df["Price"]<0,"Price"]=mean_price
print(df["Price"])

#fix the quality

df.fillna({"Quantity":1},inplace=True)
df.loc[df["Quantity"]<0,"Quantity"]=1
print(df["Quantity"])

#fix rating
mean_price=df["Rating"].mean()
print(mean_price)

df.fillna({"Rating":mean_price},inplace=True)

df.loc[df["Rating"]<0,"Rating"]=0
df.loc[df["Rating"]>5,"Rating"]=5
print(df["Rating"])

#fix delivery
mean_delivery_time=df["Delivery_Time_Minutes"].mean()
df.fillna({"Delivery_Time_Minutes":mean_delivery_time},inplace=True)
print(df["Delivery_Time_Minutes"])

# lowercase for consistency

df["Order_Status"]=df["Order_Status"].str.lower()
print(df["Order_Status"])

df["Payment_Method"]=df["Payment_Method"].str.lower()
print(df["Payment_Method"])

# text columns using fix white place
df=df.astype(str).apply(lambda x:x.str.strip())
print(df)

df["Price"]=df["Price"].astype(float)
df["Quantity"]=df["Quantity"].astype(float)

df["Total_Bill"]=round(df["Price"]*df["Quantity"],2)
print(df["Total_Bill"])

#new column platform commission
#20% of Total_Bill
df["Platform_Commission"]=round(df["Total_Bill"]*0.20,1)
print(df["Platform_Commission"])

# Restaurant_Earnings
df["Restaurant_Earnings"]=df["Total_Bill"]-df["Platform_Commission"]
df["Restaurant_Earnings"]=round(df["Total_Bill"]*0.80,1)
print(df["Restaurant_Earnings"])

#delivery cost
df['Delivery_Cost'] = 0
df["Distance_km"] = df["Distance_km"].astype(float)
df["Delivery_Cost"] = df["Delivery_Cost"].astype(float)
df.loc[df["Distance_km"] < 5, "Delivery_Cost"] = 20
df.loc[(df["Distance_km"] >= 5) & (df["Distance_km"] <= 10), "Delivery_Cost"] = 40
df.loc[df["Distance_km"] > 10, "Delivery_Cost"] = 60
print(df["Delivery_Cost"])

# df['Delivery_Cost']=np.where(df['Distance_km']<5,20,
# np.where(df['Distance_km']<=10,40,60))
# print(df['Delivery_Cost'])
# print("-"*40)

# new column Estimated_Profit
df["Estimated_Profit"]=df["Platform_Commission"]-df["Delivery_Cost"]
print(df["Estimated_Profit"])

#2.6 Business Model Validation
total_revenue = df["Platform_Commission"].sum()
total_delivery_cost = df["Delivery_Cost"].sum()
total_profit = df["Estimated_Profit"].sum()
avg_profit_per_order = df["Estimated_Profit"].mean()

#customer revenue
customer_revenue = df.groupby("Customer_Name")["Total_Bill"].sum()
print(customer_revenue)

#Restaurant profit
restaurant_revenue = df.groupby("Restaurant")["Estimated_Profit"].sum()
print(restaurant_revenue)


#Verify text standardization is complete

#df.to_csv("complete cleaning.csv")
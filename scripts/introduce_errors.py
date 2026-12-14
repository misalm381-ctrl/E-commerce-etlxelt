import pandas as pd
import os

SOURCE = "data/raw"
OUTPUT = "data/dirty"

os.makedirs(OUTPUT, exist_ok=True)

# Read original datasets
customers = pd.read_csv(f"{SOURCE}/customers.csv")
products = pd.read_csv(f"{SOURCE}/products.csv")
orders = pd.read_csv(f"{SOURCE}/orders.csv")
items = pd.read_csv(f"{SOURCE}/order_items.csv")

# 1. CUSTOMER DATA ERRORS

customers.loc[0, "customer_name"] = None
customers.loc[1, "email"] = "invalid-email"
customers.loc[2, "city"] = None

customers = pd.concat(
    [customers, customers.iloc[[3]]],
    ignore_index=True
)

# 2. PRODUCT DATA ERRORS

products.loc[0, "price"] = -500
products.loc[1, "stock_quantity"] = -10

products = pd.concat(
    [products, products.iloc[[2]]],
    ignore_index=True
)

# 3. ORDER DATA ERRORS

orders.loc[0, "customer_id"] = 9999
orders.loc[1, "order_date"] = "invalid-date"
orders.loc[2, "order_status"] = "Unknown"

orders = pd.concat(
    [orders, orders.iloc[[3]]],
    ignore_index=True
)

# 4. ORDER ITEM ERRORS

items.loc[0, "quantity"] = 0
items.loc[1, "unit_price"] = -100
items.loc[2, "product_id"] = 9999

items = pd.concat(
    [items, items.iloc[[3]]],
    ignore_index=True
)

# Save dirty datasets

customers.to_csv(
    f"{OUTPUT}/customers.csv", index=False
)

products.to_csv(
    f"{OUTPUT}/products.csv", index=False
)

orders.to_csv(
    f"{OUTPUT}/orders.csv", index=False
)

items.to_csv(
    f"{OUTPUT}/order_items.csv", index=False
)

print("DIRTY DATASET CREATED SUCCESSFULLY!")

print("Customers:", len(customers))
print("Products:", len(products))
print("Orders:", len(orders))
print("Order Items:", len(items))
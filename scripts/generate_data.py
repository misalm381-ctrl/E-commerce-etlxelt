import pandas as pd
import random
from datetime import datetime, timedelta
import os

random.seed(42)

OUTPUT = "data/raw"

os.makedirs(OUTPUT, exist_ok=True)

# 1. CUSTOMERS

names = [
    "Rahul", "Amit", "Priya", "Sneha", "Mahesh",
    "Rohit", "Neha", "Anjali", "Karan", "Pooja"
]

cities = [
    "Pune", "Mumbai", "Delhi",
    "Bangalore", "Hyderabad", "Chennai"
]

customers = []

for i in range(1, 101):
    name = random.choice(names)

    customers.append({
        "customer_id": i,
        "customer_name": f"{name}_{i}",
        "email": f"customer{i}@gmail.com",
        "city": random.choice(cities),
        "country": "India"
    })

pd.DataFrame(customers).to_csv(
    f"{OUTPUT}/customers.csv", index=False
)


# 2. PRODUCTS

products = [
    (1, "Laptop", "Electronics", 55000),
    (2, "Mouse", "Accessories", 800),
    (3, "Keyboard", "Accessories", 1500),
    (4, "Monitor", "Electronics", 12000),
    (5, "Headphones", "Accessories", 2500),
    (6, "Mobile", "Electronics", 25000),
    (7, "Tablet", "Electronics", 18000),
    (8, "Webcam", "Accessories", 3000),
    (9, "Printer", "Electronics", 9000),
    (10, "Speaker", "Accessories", 4000)
]

product_data = []

for pid, name, category, price in products:
    product_data.append({
        "product_id": pid,
        "product_name": name,
        "category": category,
        "price": price,
        "stock_quantity": random.randint(10, 100)
    })

pd.DataFrame(product_data).to_csv(
    f"{OUTPUT}/products.csv", index=False
)


# 3. ORDERS

orders = []

for i in range(1, 201):
    order_date = datetime.now() - timedelta(
        days=random.randint(1, 365)
    )

    orders.append({
        "order_id": i,
        "customer_id": random.randint(1, 100),
        "order_date": order_date,
        "order_status": random.choice(
            ["Pending", "Completed", "Cancelled"]
        )
    })

pd.DataFrame(orders).to_csv(
    f"{OUTPUT}/orders.csv", index=False
)


# 4. ORDER ITEMS

order_items = []
item_id = 1

for order in orders:

    number_of_items = random.randint(1, 3)

    selected_products = random.sample(
        product_data, number_of_items
    )

    for product in selected_products:

        order_items.append({
            "order_item_id": item_id,
            "order_id": order["order_id"],
            "product_id": product["product_id"],
            "quantity": random.randint(1, 4),
            "unit_price": product["price"]
        })

        item_id += 1

pd.DataFrame(order_items).to_csv(
    f"{OUTPUT}/order_items.csv", index=False
)


print("DATASET GENERATION COMPLETED!")

print("Customers:", len(customers))
print("Products:", len(products))
print("Orders:", len(orders))
print("Order Items:", len(order_items))

print("CSV files saved in:", OUTPUT)
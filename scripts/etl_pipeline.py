import os
import re
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "dirty"

load_dotenv(BASE_DIR / ".env")

url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 5432)),
    database=os.getenv("DB_NAME")
)

engine = create_engine(url)


# ==========================================
# 2. DATA EXTRACTION
# ==========================================

def extract_data():

    print("\n========== DATA EXTRACTION ==========")

    files = {
        "customers": "customers.csv",
        "products": "products.csv",
        "orders": "orders.csv",
        "order_items": "order_items.csv"
    }

    data = {}

    for name, filename in files.items():

        file_path = DATA_PATH / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Missing dataset: {file_path}"
            )

        data[name] = pd.read_csv(file_path)

        print(f"{name}: {len(data[name])} records extracted")

    return data


# ==========================================
# 3. DATA QUALITY FUNCTION
# ==========================================

def remove_duplicates(df, column):

    before = len(df)

    df = df.drop_duplicates(
        subset=[column],
        keep="first"
    )

    removed = before - len(df)

    print(f"Duplicates removed: {removed}")

    return df


def validate_email(email):

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.fullmatch(pattern, str(email)))


# ==========================================
# 4. DATA TRANSFORMATION
# ==========================================

def transform_data(data):

    print("\n========== DATA TRANSFORMATION ==========")

    customers = data["customers"].copy()
    products = data["products"].copy()
    orders = data["orders"].copy()
    items = data["order_items"].copy()

    initial_counts = {
        "customers": len(customers),
        "products": len(products),
        "orders": len(orders),
        "order_items": len(items)
    }

    # --------------------------------------
    # CUSTOMER CLEANING
    # --------------------------------------

    print("\nCleaning Customers...")

    customers["customer_id"] = pd.to_numeric(
        customers["customer_id"],
        errors="coerce"
    )

    customers = customers.dropna(
        subset=["customer_id", "customer_name", "email"]
    )

    customers["customer_id"] = customers[
        "customer_id"
    ].astype(int)

    customers["customer_name"] = (
        customers["customer_name"].astype(str).str.strip()
    )

    customers["email"] = (
        customers["email"].astype(str).str.strip().str.lower()
    )

    customers["city"] = customers["city"].fillna("Unknown")

    customers["country"] = customers["country"].fillna("Unknown")

    customers = customers[
        customers["email"].apply(validate_email)
    ]

    customers = customers[
        customers["customer_name"] != ""
    ]

    customers = remove_duplicates(
        customers, "customer_id"
    )

    # --------------------------------------
    # PRODUCT CLEANING
    # --------------------------------------

    print("\nCleaning Products...")

    products["product_id"] = pd.to_numeric(
        products["product_id"],
        errors="coerce"
    )

    products["price"] = pd.to_numeric(
        products["price"],
        errors="coerce"
    )

    products["stock_quantity"] = pd.to_numeric(
        products["stock_quantity"],
        errors="coerce"
    )

    products = products.dropna(
        subset=[
            "product_id",
            "product_name",
            "price",
            "stock_quantity"
        ]
    )

    products["product_id"] = products[
        "product_id"
    ].astype(int)

    products["stock_quantity"] = products[
        "stock_quantity"
    ].astype(int)

    products["product_name"] = (
        products["product_name"].astype(str).str.strip()
    )

    products["category"] = (
        products["category"].fillna("Unknown")
    )

    products = products[
        (products["price"] >= 0) &
        (products["stock_quantity"] >= 0) &
        (products["product_name"] != "")
    ]

    products = remove_duplicates(
        products, "product_id"
    )

    # --------------------------------------
    # ORDER CLEANING
    # --------------------------------------

    print("\nCleaning Orders...")

    orders["order_id"] = pd.to_numeric(
        orders["order_id"],
        errors="coerce"
    )

    orders["customer_id"] = pd.to_numeric(
        orders["customer_id"],
        errors="coerce"
    )

    orders = orders.dropna(
        subset=["order_id", "customer_id", "order_date"]
    )

    orders["order_id"] = orders["order_id"].astype(int)

    orders["customer_id"] = orders["customer_id"].astype(int)

    orders["order_date"] = pd.to_datetime(
        orders["order_date"],
        errors="coerce"
    )

    orders["order_status"] = (
        orders["order_status"].astype(str).str.strip().str.title()
    )

    orders = orders.dropna(
        subset=["order_date"]
    )

    orders = orders[
        orders["order_status"].isin(
            ["Pending", "Completed", "Cancelled"]
        )
    ]

    # Only retain orders belonging to valid customers

    orders = orders[
        orders["customer_id"].isin(
            customers["customer_id"]
        )
    ]

    orders = remove_duplicates(
        orders, "order_id"
    )

    # --------------------------------------
    # ORDER ITEMS CLEANING
    # --------------------------------------

    print("\nCleaning Order Items...")

    numeric_columns = [
        "order_item_id",
        "order_id",
        "product_id",
        "quantity",
        "unit_price"
    ]

    for column in numeric_columns:

        items[column] = pd.to_numeric(
            items[column],
            errors="coerce"
        )

    items = items.dropna(
        subset=numeric_columns
    )

    integer_columns = [
        "order_item_id",
        "order_id",
        "product_id",
        "quantity"
    ]

    for column in integer_columns:

        items[column] = items[column].astype(int)

    items = items[
        (items["quantity"] > 0) &
        (items["unit_price"] >= 0)
    ]

    # Validate foreign key relationships

    items = items[
        items["order_id"].isin(
            orders["order_id"]
        )
    ]

    items = items[
        items["product_id"].isin(
            products["product_id"]
        )
    ]

    items = remove_duplicates(
        items, "order_item_id"
    )

    # --------------------------------------
    # DATA QUALITY SUMMARY
    # --------------------------------------

    cleaned_data = {
        "customers": customers,
        "products": products,
        "orders": orders,
        "order_items": items
    }

    print("\n========== DATA QUALITY REPORT ==========")

    for name, df in cleaned_data.items():

        original = initial_counts[name]

        clean = len(df)

        rejected = original - clean

        print(f"\nTable: {name}")
        print(f"Original records: {original}")
        print(f"Valid records: {clean}")
        print(f"Rejected records: {rejected}")

    return cleaned_data


# ==========================================
# 5. LOAD DATA INTO POSTGRESQL
# ==========================================

def load_data(data):

    print("\n========== DATABASE LOADING ==========")

    with engine.begin() as connection:

        # Clear previous staging data

        connection.execute(text("""
            TRUNCATE TABLE
                staging.order_items,
                staging.orders,
                staging.products,
                staging.customers
            RESTART IDENTITY;
        """))

        # Load parent tables first

        for table in ["customers", "products", "orders", "order_items"]:

            data[table].to_sql(
                name=table,
                con=connection,
                schema="staging",
                if_exists="append",
                index=False
            )

            print(
                f"{table}: {len(data[table])} records loaded"
            )

        # Synchronize PostgreSQL ID sequences

        sequence_columns = {
            "customers": "customer_id",
            "products": "product_id",
            "orders": "order_id",
            "order_items": "order_item_id"
        }

        for table, column in sequence_columns.items():

            connection.execute(
                text(f"""
                    SELECT setval(
                        pg_get_serial_sequence(
                            'staging.{table}',
                            '{column}'
                        ),
                        COALESCE(
                            (SELECT MAX({column})
                             FROM staging.{table}),
                            1
                        ),
                        EXISTS(
                            SELECT 1
                            FROM staging.{table}
                        )
                    )
                """)
            )

    print("\nAll data loaded successfully!")


# ==========================================
# 6. DATABASE VERIFICATION
# ==========================================

def verify_data():

    print("\n========== DATABASE VERIFICATION ==========")

    tables = [
        "customers",
        "products",
        "orders",
        "order_items"
    ]

    with engine.connect() as connection:

        for table in tables:

            count = connection.execute(
                text(
                    f"SELECT COUNT(*) FROM staging.{table}"
                )
            ).scalar()

            print(f"{table}: {count} records")

    print("\nDatabase verification completed!")


# ==========================================
# 7. MAIN ETL PIPELINE
# ==========================================

def main():

    print("\n====================================")
    print("       E-COMMERCE ETL PIPELINE")
    print("====================================")

    try:

        # Extraction
        extracted_data = extract_data()

        # Transformation and data quality
        cleaned_data = transform_data(extracted_data)

        # Loading
        load_data(cleaned_data)

        # Verification
        verify_data()

        print("\n====================================")
        print(" ETL PIPELINE COMPLETED SUCCESSFULLY")
        print("====================================")

    except Exception as error:

        print("\nETL PIPELINE FAILED!")

        print("Error:", error)

        raise

    finally:

        engine.dispose()


if __name__ == "__main__":

    main()
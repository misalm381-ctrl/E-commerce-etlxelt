import os
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text


# =================================
# 1. CONFIGURATION
# =================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "dirty"

load_dotenv(BASE_DIR / ".env")

url = URL.create(
    "postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 5432)),
    database=os.getenv("DB_NAME")
)

engine = create_engine(url)


# =================================
# 2. EXTRACT AND LOAD RAW DATA
# =================================

def extract_and_load():

    print("\nEXTRACTING RAW DATA...")

    tables = [
        "customers",
        "products",
        "orders",
        "order_items"
    ]

    with engine.begin() as connection:

        for table in tables:

            file_path = DATA_PATH / f"{table}.csv"

            df = pd.read_csv(
                file_path,
                dtype=str,
                keep_default_na=False
            )

            # Store every source column as text
            df = df.astype(str)

            df.to_sql(
                name=table,
                con=connection,
                schema="raw",
                if_exists="replace",
                index=False,
                dtype={
                    column: __import__(
                        "sqlalchemy"
                    ).Text()
                    for column in df.columns
                }
            )

            print(
                f"{table}: {len(df)} raw records loaded"
            )

    print("\nRAW DATA LOADING COMPLETED!")


# =================================
# 3. TRANSFORM USING SQL
# =================================

def transform_data():

    print("\nTRANSFORMING DATA USING SQL...")

    with engine.begin() as connection:

        # Clear old staging records

        connection.execute(text("""
            TRUNCATE TABLE
                staging.order_items,
                staging.orders,
                staging.products,
                staging.customers
            RESTART IDENTITY;
        """))

        # -----------------------------
        # CUSTOMERS
        # -----------------------------

        connection.execute(text("""
            INSERT INTO staging.customers
            (
                customer_id,
                customer_name,
                email,
                city,
                country
            )

            SELECT DISTINCT ON (customer_id)
                customer_id::INTEGER,
                TRIM(customer_name),
                LOWER(TRIM(email)),
                COALESCE(NULLIF(TRIM(city), ''), 'Unknown'),
                COALESCE(NULLIF(TRIM(country), ''), 'Unknown')

            FROM raw.customers

            WHERE customer_id ~ '^[0-9]+$'
              AND NULLIF(TRIM(customer_name), '') IS NOT NULL
              AND email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$'

            ORDER BY customer_id
        """))

        # -----------------------------
        # PRODUCTS
        # -----------------------------

        connection.execute(text("""
            INSERT INTO staging.products
            (
                product_id,
                product_name,
                category,
                price,
                stock_quantity
            )

            SELECT DISTINCT ON (product_id)
                product_id::INTEGER,
                TRIM(product_name),
                COALESCE(NULLIF(TRIM(category), ''), 'Unknown'),
                price::NUMERIC(10,2),
                stock_quantity::INTEGER

            FROM raw.products

            WHERE product_id ~ '^[0-9]+$'
              AND price ~ '^[0-9]+(\\.[0-9]+)?$'
              AND stock_quantity ~ '^[0-9]+$'
              AND TRIM(product_name) <> ''

            ORDER BY product_id
        """))

        # -----------------------------
        # ORDERS
        # -----------------------------

        connection.execute(text("""
            INSERT INTO staging.orders
            (
                order_id,
                customer_id,
                order_date,
                order_status
            )

            SELECT DISTINCT ON (r.order_id)
                r.order_id::INTEGER,
                r.customer_id::INTEGER,
                r.order_date::TIMESTAMP,
                INITCAP(TRIM(r.order_status))

            FROM raw.orders r

            INNER JOIN staging.customers c
                ON c.customer_id = r.customer_id::INTEGER

            WHERE r.order_id ~ '^[0-9]+$'
              AND r.customer_id ~ '^[0-9]+$'
              AND r.order_date ~ '^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}:\\d{2}'
              AND r.order_status IN
                  ('Pending', 'Completed', 'Cancelled')

            ORDER BY r.order_id
        """))

        # -----------------------------
        # ORDER ITEMS
        # -----------------------------

        connection.execute(text("""
            INSERT INTO staging.order_items
            (
                order_item_id,
                order_id,
                product_id,
                quantity,
                unit_price
            )

            SELECT DISTINCT ON (r.order_item_id)
                r.order_item_id::INTEGER,
                r.order_id::INTEGER,
                r.product_id::INTEGER,
                r.quantity::INTEGER,
                r.unit_price::NUMERIC(10,2)

            FROM raw.order_items r

            INNER JOIN staging.orders o
                ON o.order_id = r.order_id::INTEGER

            INNER JOIN staging.products p
                ON p.product_id = r.product_id::INTEGER

            WHERE r.order_item_id ~ '^[0-9]+$'
              AND r.order_id ~ '^[0-9]+$'
              AND r.product_id ~ '^[0-9]+$'
              AND r.quantity ~ '^[0-9]+$'
              AND r.unit_price ~ '^[0-9]+(\\.[0-9]+)?$'
              AND r.quantity::INTEGER > 0

            ORDER BY r.order_item_id
        """))

        # Synchronize sequences

        for table, column in [
            ("customers", "customer_id"),
            ("products", "product_id"),
            ("orders", "order_id"),
            ("order_items", "order_item_id")
        ]:

            connection.execute(text(f"""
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
                        SELECT 1 FROM staging.{table}
                    )
                )
            """))

    print("SQL TRANSFORMATION COMPLETED!")


# =================================
# 4. DATA QUALITY REPORT
# =================================

def verify_data():

    print("\nDATABASE QUALITY REPORT")

    tables = [
        "customers",
        "products",
        "orders",
        "order_items"
    ]

    with engine.connect() as connection:

        for table in tables:

            raw_count = connection.execute(
                text(f"SELECT COUNT(*) FROM raw.{table}")
            ).scalar()

            clean_count = connection.execute(
                text(f"SELECT COUNT(*) FROM staging.{table}")
            ).scalar()

            print(f"\nTable: {table}")
            print(f"Raw Records: {raw_count}")
            print(f"Clean Records: {clean_count}")
            print(f"Rejected Records: {raw_count-clean_count}")


# =================================
# 5. MAIN PROGRAM
# =================================

def main():

    try:

        print("\n==============================")
        print("       ELT DATA PIPELINE")
        print("==============================")

        extract_and_load()

        transform_data()

        verify_data()

        print("\nELT PIPELINE COMPLETED SUCCESSFULLY!")

    except Exception as error:

        print("\nELT PIPELINE FAILED!")
        print(error)

        raise

    finally:

        engine.dispose()


if __name__ == "__main__":

    main()
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL

# Load environment variables
load_dotenv()

# Database configuration
connection_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME")
)

# Create database engine
engine = create_engine(connection_url)

# Test connection
try:
    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT current_database();")
        )

        print("Connected successfully!")

        print("Database:", result.scalar())

except Exception as error:
    print("Database connection failed!")
    print(error)

finally:
    engine.dispose()
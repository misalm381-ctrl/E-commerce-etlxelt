# E-commerce ETL and ELT Data Pipeline

## Project Overview

This project demonstrates an end-to-end E-commerce Data Engineering pipeline using Python, Pandas, and PostgreSQL.

The project generates synthetic e-commerce data, introduces data quality issues, cleans and validates the data, and loads it into a PostgreSQL database.

It demonstrates two data integration approaches: ETL (Extract, Transform, Load) and ELT (Extract, Load, Transform).

## Project Objectives

- Generate sample e-commerce datasets.
- Understand and implement ETL and ELT workflows.
- Identify and handle dirty data.
- Perform data cleaning and validation using Pandas.
- Store structured data in PostgreSQL.
- Perform SQL transformations and analysis.
- Build analytics views for business reporting.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and processing |
| Pandas | Data cleaning and transformation |
| PostgreSQL | Relational database |
| SQL | Data transformation and analysis |
| SQLAlchemy | Python-to-database connectivity |
| Psycopg | PostgreSQL database driver |
| Git | Version control |
| GitHub | Project hosting |

## Project Structure

```text
DataEngineeringProject/
│
├── data/
│   ├── raw/
│   ├── dirty/
│   └── processed/
│
├── scripts/
│   ├── generate_data.py
│   ├── introduce_errors.py
│   ├── db_connection.py
│   ├── etl_pipeline.py
│   └── elt_pipeline.py
│
├── sql/
├── logs/
├── .gitignore
├── .env
└── README.md
```

## Dataset

The project uses synthetically generated e-commerce data.

| Dataset | Records |
|---|---:|
| Customers | 100 |
| Products | 10 |
| Orders | 200 |
| Order Items | 412 |

The datasets contain customer, product, order, and order-item information.

## ETL Pipeline

ETL stands for Extract, Transform, Load.

1. Extract: Read source CSV files using Pandas.
2. Transform: Clean missing values, remove duplicates, validate records, and handle invalid data.
3. Load: Insert cleaned records into PostgreSQL staging tables.

## ELT Pipeline

ELT stands for Extract, Load, Transform.

1. Extract: Read source CSV files.
2. Load: Load raw data into PostgreSQL.
3. Transform: Use SQL queries to clean and transform raw data into staging tables.

## Database Architecture

The PostgreSQL database uses three schemas:

- **raw:** Stores source data before transformation.
- **staging:** Stores cleaned and validated data.
- **analytics:** Contains views designed for business reporting.

Main staging tables:

- customers
- products
- orders
- order_items

## Analytics Layer

The project includes analytical views designed to support:

- Customer purchasing analysis
- Product sales analysis
- Daily sales analysis
- Category-wise revenue analysis

## Learning Outcomes

Through this project, I practiced:

- Python-based data extraction
- Pandas data manipulation
- ETL and ELT pipeline development
- PostgreSQL database management
- SQL joins, aggregations, and views
- Data quality checks
- Git and GitHub version control

## Author

**Mahesh Vitthal Misal**

GitHub: https://github.com/misalm381-ctrl

import sqlite3
import random
from pathlib import Path
from datetime import datetime, timedelta


# --------------------------------------------------
# 1. DATABASE LOCATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "shop.db"

# Fixed seed makes random data repeatable
random.seed(42)


# --------------------------------------------------
# 2. SAMPLE DATA
# --------------------------------------------------

first_names = [
    "Tharun", "Arjun", "Rahul", "Priya", "Ananya",
    "Kiran", "Sneha", "Ravi", "Meera", "Vikram",
    "Asha", "Rohit", "Divya", "Sai", "Neha"
]

last_names = [
    "Kumar", "Sharma", "Reddy", "Patel", "Verma",
    "Rao", "Singh", "Gupta", "Das", "Nair"
]

cities = [
    "Hyderabad", "Bengaluru", "Chennai",
    "Mumbai", "Delhi", "Pune",
    "Vijayawada", "Kolkata", "Jaipur", "Kochi"
]

products = [
    ("Laptop", "Electronics", 65000),
    ("Smartphone", "Electronics", 25000),
    ("Headphones", "Electronics", 2000),
    ("Keyboard", "Accessories", 1500),
    ("Mouse", "Accessories", 800),
    ("Monitor", "Electronics", 12000),
    ("Smart Watch", "Electronics", 5000),
    ("USB Cable", "Accessories", 300),
    ("Power Bank", "Accessories", 1800),
    ("Tablet", "Electronics", 18000),
    ("Office Chair", "Furniture", 7500),
    ("Desk", "Furniture", 9000),
    ("Notebook", "Stationery", 100),
    ("Pen Set", "Stationery", 250),
    ("Backpack", "Accessories", 1500),
    ("Water Bottle", "Lifestyle", 500),
    ("Coffee Maker", "Home Appliances", 3500),
    ("Blender", "Home Appliances", 2800),
    ("Running Shoes", "Fashion", 3000),
    ("T-Shirt", "Fashion", 700),
    ("Jeans", "Fashion", 1800),
    ("Jacket", "Fashion", 2500),
    ("Book", "Books", 400),
    ("Desk Lamp", "Home Appliances", 1200),
    ("Printer", "Electronics", 8500),
    ("Webcam", "Electronics", 2200),
    ("Speaker", "Electronics", 3200),
    ("Sunglasses", "Fashion", 1000),
    ("Wallet", "Fashion", 900),
    ("Travel Bag", "Accessories", 2800)
]

order_statuses = ["completed", "pending", "cancelled", "shipped"]


# --------------------------------------------------
# 3. CREATE DATABASE AND TABLES
# --------------------------------------------------

def create_tables(connection):

    cursor = connection.cursor()

    # Remove old tables so the script can be run again
    cursor.execute("DROP TABLE IF EXISTS order_items")
    cursor.execute("DROP TABLE IF EXISTS orders")
    cursor.execute("DROP TABLE IF EXISTS products")
    cursor.execute("DROP TABLE IF EXISTS customers")

    # Customers table
    cursor.execute("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            city TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Products table
    cursor.execute("""
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL CHECK(price >= 0),
            stock INTEGER NOT NULL CHECK(stock >= 0)
        )
    """)

    # Orders table
    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id)
        )
    """)

    # Order items table
    cursor.execute("""
        CREATE TABLE order_items (
            item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            unit_price REAL NOT NULL CHECK(unit_price >= 0),
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id),
            FOREIGN KEY (product_id)
                REFERENCES products(product_id)
        )
    """)

    connection.commit()


# --------------------------------------------------
# 4. INSERT CUSTOMERS
# --------------------------------------------------

def insert_customers(connection):

    cursor = connection.cursor()
    customer_records = []

    for customer_id in range(1, 101):

        name = (
            random.choice(first_names)
            + " "
            + random.choice(last_names)
        )

        email = f"customer{customer_id}@example.com"
        city = random.choice(cities)

        created_at = datetime(2023, 1, 1) + timedelta(
            days=random.randint(0, 700)
        )

        customer_records.append((
            customer_id,
            name,
            email,
            city,
            created_at.strftime("%Y-%m-%d")
        ))

    cursor.executemany("""
        INSERT INTO customers
        (customer_id, name, email, city, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, customer_records)

    connection.commit()


# --------------------------------------------------
# 5. INSERT PRODUCTS
# --------------------------------------------------

def insert_products(connection):

    cursor = connection.cursor()
    product_records = []

    for product_id, product in enumerate(products, start=1):

        product_name, category, price = product
        stock = random.randint(10, 200)

        product_records.append((
            product_id,
            product_name,
            category,
            price,
            stock
        ))

    cursor.executemany("""
        INSERT INTO products
        (product_id, product_name, category, price, stock)
        VALUES (?, ?, ?, ?, ?)
    """, product_records)

    connection.commit()


# --------------------------------------------------
# 6. INSERT 2,000 RANDOM ORDERS
# --------------------------------------------------

def insert_orders(connection):

    cursor = connection.cursor()

    order_records = []
    item_records = []

    start_date = datetime(2024, 1, 1)

    item_id = 1

    for order_id in range(1, 2001):

        customer_id = random.randint(1, 100)

        order_date = start_date + timedelta(
            days=random.randint(0, 730)
        )

        status = random.choice(order_statuses)

        order_records.append((
            order_id,
            customer_id,
            order_date.strftime("%Y-%m-%d"),
            status
        ))

        # Each order contains between 1 and 4 products
        number_of_items = random.randint(1, 4)

        selected_products = random.sample(
            products,
            number_of_items
        )

        for product in selected_products:

            product_name, category, price = product

            product_id = products.index(product) + 1
            quantity = random.randint(1, 5)

            item_records.append((
                item_id,
                order_id,
                product_id,
                quantity,
                price
            ))

            item_id += 1

    cursor.executemany("""
        INSERT INTO orders
        (order_id, customer_id, order_date, status)
        VALUES (?, ?, ?, ?)
    """, order_records)

    cursor.executemany("""
        INSERT INTO order_items
        (item_id, order_id, product_id, quantity, unit_price)
        VALUES (?, ?, ?, ?, ?)
    """, item_records)

    connection.commit()


# --------------------------------------------------
# 7. MAIN FUNCTION
# --------------------------------------------------

def main():

    connection = sqlite3.connect(DB_PATH)

    try:
        # Enforce foreign-key relationships
        connection.execute("PRAGMA foreign_keys = ON")

        create_tables(connection)
        insert_customers(connection)
        insert_products(connection)
        insert_orders(connection)

        cursor = connection.cursor()

        print("\nDATABASE CREATED SUCCESSFULLY!")
        print("--------------------------------")

        for table in [
            "customers",
            "products",
            "orders",
            "order_items"
        ]:

            count = cursor.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count} records")

        print("\nDatabase location:")
        print(DB_PATH)

    finally:
        connection.close()


if __name__ == "__main__":
    main()


import sqlite3
import os
import csv
from datetime import datetime

DB_NAME = "ecommerce.db"
CSV_FILE = "ecommerce_sales.csv"
DB_PATH = os.path.join(os.path.dirname(__file__), DB_NAME)
CSV_PATH = os.path.join(os.path.dirname(__file__), CSV_FILE)

def create_connection():
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        print(f"Connected to SQLite database: {DB_PATH}")
    except sqlite3.Error as e:
        print(e)
    return conn

def create_tables(conn):
    cursor = conn.cursor()
    
    # Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        city TEXT,
        state TEXT
    );
    """)
    
    # Products Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT,
        price REAL
    );
    """)
    
    # Orders Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Orders (
        order_id INTEGER PRIMARY KEY,
        user_id INTEGER,
        order_date DATE,
        total_amount REAL,
        FOREIGN KEY (user_id) REFERENCES Users (user_id)
    );
    """)

    # Order Details Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS OrderDetails (
        detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        FOREIGN KEY (order_id) REFERENCES Orders (order_id),
        FOREIGN KEY (product_id) REFERENCES Products (product_id)
    );
    """)
    
    conn.commit()
    print("Tables created successfully.")

def populate_data_from_csv(conn):
    cursor = conn.cursor()
    
    if not os.path.exists(CSV_PATH):
        print(f"Error: CSV file not found at {CSV_PATH}")
        return

    users = {} # Name -> user_id
    products = {} # Product Name -> product_id
    orders = set() # Order IDs processed

    with open(CSV_PATH, 'r', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        
        for row in reader:
            # --- Users ---
            user_name = row['Customer Name']
            if user_name not in users:
                cursor.execute("INSERT INTO Users (name, city, state) VALUES (?, ?, ?)", 
                               (user_name, row['City'], row['State']))
                users[user_name] = cursor.lastrowid
            
            user_id = users[user_name]

            # --- Products ---
            product_name = row['Product Name']
            if product_name not in products:
                cursor.execute("INSERT INTO Products (name, category, price) VALUES (?, ?, ?)", 
                               (product_name, row['Category'], float(row['Price'])))
                products[product_name] = cursor.lastrowid
            
            product_id = products[product_name]

            # --- Orders ---
            order_id = int(row['Order ID'])
            if order_id not in orders:
                # Calculate total amount for the order (sum of all items) later or just use row's total amount if it's per line?
                # The CSV structure is flat, so "Total Amount" might be per line or per order. 
                # In this fake CSV, "Total Amount" seems to be Line Total (Price * Quantity).
                # But we need an Order level Total Amount. 
                # For simplicity, we'll INSERT the order first with 0 total, and update it later or sum it up.
                # Actually, let's just insert the Order record once.
                cursor.execute("INSERT INTO Orders (order_id, user_id, order_date, total_amount) VALUES (?, ?, ?, ?)", 
                               (order_id, user_id, row['Order Date'], 0.0)) # Init with 0
                orders.add(order_id)

            # --- Order Details ---
            quantity = int(row['Quantity'])
            line_total = float(row['Total Amount']) # Or Price * Quantity
            
            cursor.execute("INSERT INTO OrderDetails (order_id, product_id, quantity) VALUES (?, ?, ?)", 
                           (order_id, product_id, quantity))
            
            # Update Order Total
            cursor.execute("UPDATE Orders SET total_amount = total_amount + ? WHERE order_id = ?", (line_total, order_id))

    conn.commit()
    print(f"Data populated from {CSV_FILE} successfully.")

if __name__ == "__main__":
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH) # Start fresh
        
    conn = create_connection()
    if conn:
        create_tables(conn)
        populate_data_from_csv(conn)
        conn.close()

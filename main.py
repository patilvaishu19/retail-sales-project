import sqlite3

DB_NAME = "sales_database.db"

def run_sales_analyzer():
    # ---------------------------------------------------------
    # STEP 1: CONNECT TO DATABASE & RESET TABLES
    # ---------------------------------------------------------
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # Drop existing tables to prevent "table already exists" errors
    cursor.executescript("""
    DROP TABLE IF EXISTS sales;
    DROP TABLE IF EXISTS products;
    DROP TABLE IF EXISTS customers;

    -- Create Customers Table
    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        city TEXT NOT NULL
    );

    -- Create Products Table
    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY,
        product_name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL
    );

    -- Create Sales Table
    CREATE TABLE sales (
        sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER,
        product_id INTEGER,
        quantity INTEGER NOT NULL,
        sale_date DATE NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    );
    """)

    # ---------------------------------------------------------
    # STEP 2: INSERT SAMPLE DATA
    # ---------------------------------------------------------
    customers = [
        ('Alice Smith', 'New York'),
        ('Bob Jones', 'Chicago'),
        ('Charlie Brown', 'Los Angeles'),
        ('Diana Prince', 'Seattle')
    ]
    cursor.executemany("INSERT INTO customers (name, city) VALUES (?, ?)", customers)

    products = [
        (101, 'Laptop', 'Electronics', 1000.00),
        (102, 'Wireless Mouse', 'Electronics', 25.00),
        (103, 'Office Chair', 'Furniture', 150.00),
        (104, 'Headphones', 'Electronics', 80.00),
        (105, 'Coffee Mug', 'Home', 12.00)
    ]
    cursor.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", products)

    sales = [
        (1, 101, 1, '2024-01-10'),  # Alice bought 1 Laptop
        (1, 102, 2, '2024-01-12'),  # Alice bought 2 Mice
        (2, 103, 1, '2024-01-15'),  # Bob bought 1 Chair
        (3, 104, 2, '2024-02-01'),  # Charlie bought 2 Headphones
        (4, 101, 1, '2024-02-10'),  # Diana bought 1 Laptop
        (2, 105, 5, '2024-02-14'),  # Bob bought 5 Mugs
        (3, 102, 1, '2024-03-05'),  # Charlie bought 1 Mouse
        (1, 104, 1, '2024-03-10')   # Alice bought 1 Headphone
    ]
    cursor.executemany("INSERT INTO sales (customer_id, product_id, quantity, sale_date) VALUES (?, ?, ?, ?)", sales)

    conn.commit()

    # ---------------------------------------------------------
    # STEP 3: RUN ANALYTICAL REPORTS
    # ---------------------------------------------------------

    # Report 1: Total Sales Revenue by Category
    print("\n==========================================")
    print(" REPORT 1: TOTAL REVENUE BY CATEGORY ")
    print("==========================================")
    query_category = """
    SELECT 
        p.category AS Category,
        SUM(s.quantity) AS Items_Sold,
        SUM(s.quantity * p.price) AS Total_Revenue
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    GROUP BY p.category
    ORDER BY Total_Revenue DESC;
    """
    cursor.execute(query_category)
    print(f"{'Category':<15} | {'Items Sold':<10} | {'Total Revenue ($)':<15}")
    print("-" * 48)
    for row in cursor.fetchall():
        print(f"{row[0]:<15} | {row[1]:<10} | ${row[2]:<15.2f}")

    # Report 2: Total Money Spent by Customer
    print("\n==========================================")
    print(" REPORT 2: TOTAL SPENT BY CUSTOMER ")
    print("==========================================")
    query_customer = """
    SELECT 
        c.name AS Customer_Name,
        c.city AS City,
        SUM(s.quantity * p.price) AS Total_Spent
    FROM customers c
    JOIN sales s ON c.customer_id = s.customer_id
    JOIN products p ON s.product_id = p.product_id
    GROUP BY c.customer_id, c.name, c.city
    ORDER BY Total_Spent DESC;
    """
    cursor.execute(query_customer)
    print(f"{'Customer Name':<15} | {'City':<12} | {'Total Spent ($)':<15}")
    print("-" * 48)
    for row in cursor.fetchall():
        print(f"{row[0]:<15} | {row[1]:<12} | ${row[2]:<15.2f}")

    # Close connection
    conn.close()

if __name__ == "__main__":
    run_sales_analyzer()
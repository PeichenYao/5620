#!/usr/bin/env python3
"""
Generate random sales data for the last 3 months
"""
import sqlite3
import random
from datetime import datetime, timedelta
from decimal import Decimal

def generate_random_sales_data():
    """Generate random sales records for the last 3 months"""

    # Connect to database
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()

    # Get existing products
    cursor.execute("""
        SELECT id, name, price
        FROM products
        WHERE is_active = 1
        ORDER BY RANDOM()
        LIMIT 50
    """)
    products = cursor.fetchall()

    if not products:
        print("No products found!")
        return

    # Get customers for realism
    cursor.execute("SELECT id FROM users WHERE user_type = 'customer' LIMIT 100")
    customers = cursor.fetchall()

    # Regions
    regions = ['North America', 'Europe', 'Asia', 'South America', 'Australia', 'Africa']

    # Calculate date range (last 3 months)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)

    print(f"Generating sales data from {start_date.date()} to {end_date.date()}")
    print(f"Found {len(products)} products and {len(customers)} customers")

    # Generate sales records
    total_records = 0

    for product_id, product_name, base_price in products:
        # Generate 5-30 sales records per product
        num_sales = random.randint(5, 30)

        for _ in range(num_sales):
            # Random date within the last 3 months
            sale_date = start_date + timedelta(
                days=random.randint(0, 89),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )

            # Price variation (±10% from base price)
            price_variation = random.uniform(0.9, 1.1)
            unit_price = round(float(base_price) * price_variation, 2)

            # Random quantity (1-5 units)
            quantity = random.randint(1, 5)

            # Calculate total amount
            total_amount = round(unit_price * quantity, 2)

            # Random customer (or None for anonymous)
            customer_id = random.choice(customers)[0] if customers and random.random() > 0.2 else None

            # Random region
            region = random.choice(regions)

            # Insert sales record
            cursor.execute("""
                INSERT INTO sales_records
                (product_id, product_name, quantity, unit_price, total_amount, sale_date, customer_id, region)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (product_id, product_name, quantity, unit_price, total_amount, sale_date, customer_id, region))

            total_records += 1

    # Commit transaction
    conn.commit()

    # Verify data generation
    cursor.execute("SELECT COUNT(*) FROM sales_records")
    inserted_count = cursor.fetchone()[0]

    # Get summary statistics
    cursor.execute("""
        SELECT
            COUNT(*) as total_sales,
            SUM(total_amount) as total_revenue,
            AVG(total_amount) as avg_sale_amount,
            MIN(sale_date) as earliest_sale,
            MAX(sale_date) as latest_sale
        FROM sales_records
    """)

    stats = cursor.fetchone()

    print(f"\n✅ Successfully generated {total_records} new sales records!")
    print(f"📊 Total sales records in database: {inserted_count}")
    print(f"💰 Total revenue: ${stats[1]:.2f}" if stats[1] else "💰 Total revenue: $0.00")
    print(f"📈 Average sale amount: ${stats[2]:.2f}" if stats[2] else "📈 Average sale amount: $0.00")
    print(f"📅 Date range: {stats[3]} to {stats[4]}")

    # Top products by sales
    cursor.execute("""
        SELECT
            product_name,
            SUM(quantity) as total_quantity,
            SUM(total_amount) as total_revenue,
            AVG(unit_price) as avg_price,
            COUNT(*) as sales_count
        FROM sales_records
        GROUP BY product_name
        ORDER BY total_quantity DESC
        LIMIT 10
    """)

    top_products = cursor.fetchall()
    print(f"\n🏆 Top 10 Products by Quantity Sold:")
    for i, (name, qty, revenue, avg_price, count) in enumerate(top_products, 1):
        print(f"{i:2d}. {name:<30} | Qty: {qty:>3} | Revenue: ${revenue:>8.2f} | Avg Price: ${avg_price:>7.2f} | Sales: {count}")

    conn.close()
    print(f"\n✨ Sales data generation completed successfully!")

if __name__ == "__main__":
    generate_random_sales_data()
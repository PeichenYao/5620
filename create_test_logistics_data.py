#!/usr/bin/env python3
"""
Create comprehensive test logistics data for testing
"""

import sqlite3
from datetime import datetime, timedelta
import random

def create_test_logistics_data():
    """Create realistic test logistics data"""

    # Connect to database
    conn = sqlite3.connect('ecommerce.db')
    cursor = conn.cursor()

    # Get test customer and merchant IDs
    cursor.execute("SELECT id, username FROM users WHERE username IN ('testcustomer', 'testmerchant')")
    users = cursor.fetchall()
    user_dict = {username: user_id for user_id, username in users}

    customer_id = user_dict['testcustomer']
    merchant_id = user_dict['testmerchant']

    # Get some products
    cursor.execute("SELECT id, name FROM products WHERE owner_id = ? LIMIT 10", (merchant_id,))
    products = cursor.fetchall()

    if len(products) < 4:
        print("Need at least 4 products for realistic test data")
        conn.close()
        return

    # Generate realistic logistics data
    test_data = [
        {
            'order_id': 'ORD-2025-A1B2',
            'product_id': products[0][0],
            'product_name': products[0][1],
            'status': 'Out for Delivery',
            'tracking_number': 'FDX789456123',
            'carrier': 'FedEx',
            'estimated_delivery': (datetime.now() + timedelta(hours=4)).strftime('%Y-%m-%d %H:%M:%S'),
            'current_location': 'Local Distribution Center - Dallas, TX',
            'days_ago': 0
        },
        {
            'order_id': 'ORD-2025-C3D4',
            'product_id': products[1][0],
            'product_name': products[1][1],
            'status': 'In Transit',
            'tracking_number': 'UPS456789123',
            'carrier': 'UPS',
            'estimated_delivery': (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S'),
            'current_location': 'Chicago Hub, Illinois',
            'days_ago': 1
        },
        {
            'order_id': 'ORD-2025-E5F6',
            'product_id': products[2][0],
            'product_name': products[2][1],
            'status': 'Shipped',
            'tracking_number': 'USPS123789456',
            'carrier': 'USPS',
            'estimated_delivery': (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S'),
            'current_location': 'Louisville Processing Center, Kentucky',
            'days_ago': 2
        },
        {
            'order_id': 'ORD-2025-G7H8',
            'product_id': products[3][0],
            'product_name': products[3][1],
            'status': 'Processing',
            'tracking_number': None,
            'carrier': None,
            'estimated_delivery': (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S'),
            'current_location': 'Warehouse - Preparing for shipment',
            'days_ago': 3
        },
        {
            'order_id': 'ORD-2025-I9J0',
            'product_id': products[0][0],
            'product_name': products[0][1],
            'status': 'In Transit',
            'tracking_number': 'DHL987654321',
            'carrier': 'DHL',
            'estimated_delivery': (datetime.now() + timedelta(days=1, hours=6)).strftime('%Y-%m-%d %H:%M:%S'),
            'current_location': 'Los Angeles International Hub, CA',
            'days_ago': 1
        },
        {
            'order_id': 'ORD-2025-K1L2',
            'product_id': products[1][0],
            'product_name': products[1][1],
            'status': 'Out for Delivery',
            'tracking_number': 'ONTR567890123',
            'carrier': 'OnTrac',
            'estimated_delivery': (datetime.now() + timedelta(hours=2)).strftime('%Y-%m-%d %H:%M:%S'),
            'current_location': 'Last Mile Facility - Fort Worth, TX',
            'days_ago': 0
        }
    ]

    # Insert test data
    for data in test_data:
        created_at = (datetime.now() - timedelta(days=data['days_ago'])).strftime('%Y-%m-%d %H:%M:%S')
        updated_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        cursor.execute("""
            INSERT INTO logistics_tracking
            (order_id, customer_id, merchant_id, product_id, status, tracking_number,
             carrier, estimated_delivery, current_location, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data['order_id'], customer_id, merchant_id, data['product_id'],
            data['status'], data['tracking_number'], data['carrier'],
            data['estimated_delivery'], data['current_location'],
            created_at, updated_at
        ))

    conn.commit()
    conn.close()

    print(f"✅ Created {len(test_data)} test logistics records")
    print("\n📦 Test Data Summary:")
    for data in test_data:
        print(f"  {data['order_id']}: {data['product_name']} - {data['status']} ({data['carrier']})")

    return test_data

def display_current_logistics():
    """Display current logistics data"""
    conn = sqlite3.connect('ecommerce.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT lt.order_id, p.name as product_name, lt.status, lt.carrier,
               lt.tracking_number, lt.estimated_delivery, lt.current_location
        FROM logistics_tracking lt
        JOIN products p ON lt.product_id = p.id
        ORDER BY lt.estimated_delivery ASC
    """)

    records = cursor.fetchall()
    conn.close()

    print(f"\n📋 Current Logistics Records ({len(records)} total):")
    print("=" * 60)

    for record in records:
        print(f"\n📦 Order {record['order_id']}:")
        print(f"   Product: {record['product_name']}")
        print(f"   Status: {record['status']}")
        print(f"   Carrier: {record['carrier'] or 'Not assigned'}")
        print(f"   Tracking: {record['tracking_number'] or 'Not assigned'}")
        print(f"   Expected: {record['estimated_delivery']}")
        print(f"   Location: {record['current_location']}")

if __name__ == "__main__":
    print("🚀 Creating Test Logistics Data")
    print("=" * 40)

    create_test_logistics_data()
    display_current_logistics()

    print("\n🎯 Ready for testing!")
    print("\n💡 Test scenarios you can try:")
    print('1. "Where is my order?" - Should show all active orders')
    print('2. "When will ORD-2025-A1B2 arrive?" - Should show specific order')
    print('3. "Track package FDX789456123" - Should show tracking info')
    print('4. "Is anything coming today?" - Should show today\'s deliveries')
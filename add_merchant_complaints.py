#!/usr/bin/env python3
"""
Add 10 unsolved complaints specifically for merchant testmerchant2
"""

import sqlite3
import uuid
from datetime import datetime, timedelta
import random

def add_merchant_complaints():
    """Add 10 unsolved complaints for merchant testmerchant2"""

    # Get testmerchant2 products and create realistic complaints
    merchant_complaints_data = [
        {
            'user_id': 7,  # johndoe
            'product_id': 1062,  # Sony WH-1000XM5 Wireless Headphones
            'complaint_text': 'The Sony WH-1000XM5 headphones arrived with noticeable scratches on the ear cups. For a premium product costing $399.99, this quality is completely unacceptable. The packaging was also damaged suggesting poor handling.',
            'urgency_score': 4
        },
        {
            'user_id': 18,  # customer_test
            'product_id': 1041,  # Vitamix 5200 Blender
            'complaint_text': 'The Vitamix blender motor started making a loud grinding noise after just 3 uses. The warranty card says this should be covered but customer service is unresponsive. I need this for my small business!',
            'urgency_score': 3
        },
        {
            'user_id': 17,  # mtest1
            'product_id': 1030,  # Peloton Bike+
            'complaint_text': 'The Peloton Bike+ screen keeps freezing during workouts. I paid $2495 for this equipment and it\'s barely usable. The tech support team keeps saying they\'ll call back but never do.',
            'urgency_score': 4
        },
        {
            'user_id': 7,  # johndoe
            'product_id': 1023,  # ASUS ROG Zephyrus G16
            'complaint_text': 'The gaming laptop arrived with a dead pixel right in the center of the screen. For a $1850 gaming laptop, this defect makes the device unusable for gaming. Requesting immediate replacement.',
            'urgency_score': 4
        },
        {
            'user_id': 18,  # customer_test
            'product_id': 1018,  # Sennheiser Momentum 4 Wireless
            'complaint_text': 'The Sennheiser headphones lose Bluetooth connection every 10-15 minutes. I\'ve updated firmware, tried different devices, but the issue persists. This is a known defect according to online forums.',
            'urgency_score': 3
        },
        {
            'user_id': 17,  # mtest1
            'product_id': 1089,  # Xbox Series X Console with Halo Infinite
            'complaint_text': 'The Xbox Series X console was advertised as new but arrived with clear signs of use - scratches on the console and a non-sealed game box. This is clearly not a brand new product as advertised.',
            'urgency_score': 4
        },
        {
            'user_id': 7,  # johndoe
            'product_id': 1039,  # Nike Metcon 8 Training Shoes
            'complaint_text': 'The Nike training shoes started falling apart after just 2 weeks of normal use. The sole is separating from the upper and the stitching is coming undone. This is poor quality for $130 shoes.',
            'urgency_score': 2
        },
        {
            'user_id': 18,  # customer_test
            'product_id': 1070,  # Away Carry-On Suitcase
            'complaint_text': 'The Away suitcase handle broke off during my first trip with it. The wheel also seems wobbly and unstable. For a $245 suitcase, this quality is extremely disappointing.',
            'urgency_score': 3
        },
        {
            'user_id': 17,  # mtest1
            'product_id': 1054,  # Clarisonic Mia Smart 3D Cleansing System
            'complaint_text': 'The Clarisonic device stopped charging after just 10 days of use. The charging port seems defective. Customer service keeps asking me to try different cables but the device itself is clearly faulty.',
            'urgency_score': 2
        },
        {
            'user_id': 7,  # johndoe
            'product_id': 1045,  # KitchenAid Stand Mixer 5-Quart
            'complaint_text': 'The KitchenAid stand mixer arrived with a dented bowl and scratches on the mixer body. The box was intact so this damage occurred before packaging. For $379.99, I expected better quality control.',
            'urgency_score': 2
        }
    ]

    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Get merchant_id for testmerchant2
        cursor.execute("SELECT id, username FROM users WHERE username = 'testmerchant2'")
        merchant_result = cursor.fetchone()
        if not merchant_result:
            print("❌ Merchant testmerchant2 not found!")
            return

        merchant_id = merchant_result[0]
        print(f"Adding 10 unsolved complaints for merchant {merchant_result[1]} (ID: {merchant_id})...")

        # Verify these products belong to testmerchant2
        product_ids = [c['product_id'] for c in merchant_complaints_data]
        cursor.execute(f"""
            SELECT id, name, owner_id
            FROM products
            WHERE id IN ({','.join(['?']*len(product_ids))})
        """, product_ids)

        products = cursor.fetchall()
        print(f"Found {len(products)} products belonging to this merchant:")
        for prod_id, prod_name, owner_id in products:
            if owner_id != merchant_id:
                print(f"⚠️  Warning: Product {prod_name} (ID: {prod_id}) belongs to merchant {owner_id}, not {merchant_id}")

        added_count = 0
        for i, complaint in enumerate(merchant_complaints_data, 1):
            # Generate UUID for complaint
            complaint_uuid = str(uuid.uuid4())

            # Generate created_at timestamp (within last 14 days to show ongoing issues)
            days_ago = random.randint(0, 14)
            hours_ago = random.randint(0, 23)
            created_at = datetime.now() - timedelta(days=days_ago, hours=hours_ago)

            # Insert complaint specifically for testmerchant2
            cursor.execute("""
                INSERT INTO complaints
                (user_id, product_id, merchant_id, complaint_text, status, uuid, score, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'pending', ?, ?, ?, ?)
            """, (
                complaint['user_id'],
                complaint['product_id'],
                merchant_id,  # Ensure it's assigned to testmerchant2
                complaint['complaint_text'],
                complaint_uuid,
                complaint['urgency_score'],  # Using urgency as initial score
                created_at.strftime('%Y-%m-%d %H:%M:%S'),
                created_at.strftime('%Y-%m-%d %H:%M:%S')
            ))

            added_count += 1
            print(f"✅ Added complaint {i}: User {complaint['user_id']} -> Product {complaint['product_id']} (Merchant: testmerchant2)")

        # Commit the transaction
        conn.commit()
        conn.close()

        print(f"\n🎉 Successfully added {added_count} unsolved complaints for merchant testmerchant2!")

        # Verify the addition
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COUNT(*)
            FROM complaints
            WHERE merchant_id = ? AND status = 'pending'
        """, (merchant_id,))
        merchant_pending_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT c.id, u.username, p.name, c.complaint_text, c.created_at
            FROM complaints c
            JOIN users u ON c.user_id = u.id
            JOIN products p ON c.product_id = p.id
            WHERE c.merchant_id = ? AND c.status = 'pending'
            ORDER BY c.created_at DESC
            LIMIT 5
        """, (merchant_id,))

        recent_complaints = cursor.fetchall()
        print(f"\n📊 Total pending complaints for testmerchant2: {merchant_pending_count}")
        print("\n📝 Recent complaints for testmerchant2:")
        for complaint_id, username, product_name, complaint_text, created_at in recent_complaints:
            print(f"  - #{complaint_id}: {username} -> {product_name}")
            print(f"    Created: {created_at}")
            print(f"    Issue: {complaint_text[:80]}...")
            print()

        conn.close()

    except Exception as e:
        print(f"❌ Error adding complaints: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()

if __name__ == "__main__":
    add_merchant_complaints()
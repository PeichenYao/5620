#!/usr/bin/env python3
"""
Add 10 unsolved complaints to the database for testing
"""

import sqlite3
import uuid
from datetime import datetime, timedelta
import random

def add_test_complaints():
    """Add 10 unsolved complaints to the database"""

    # Sample complaint data
    complaints_data = [
        {
            'user_id': 7,  # johndoe
            'product_id': 1010,  # Apple iPhone 15 Pro
            'complaint_text': 'I ordered the iPhone 15 Pro in Natural Titanium, but received the Blue Titanium color instead. This is completely wrong and I need the correct color for my business presentation next week. This is urgent!',
            'urgency': 4
        },
        {
            'user_id': 18,  # customer_test
            'product_id': 1023,  # ASUS ROG Zephyrus G16
            'complaint_text': 'The gaming laptop I received has a dead pixel right in the center of the screen. This is completely unacceptable for a premium gaming laptop that costs over $2000. I need this fixed immediately!',
            'urgency': 4
        },
        {
            'user_id': 17,  # mtest1
            'product_id': 1001,  # Adidas Originals Hoodie
            'complaint_text': 'The hoodie I ordered is supposed to be size XL but it fits more like a Medium. The sizing chart is completely misleading and now I have to go through the hassle of returns.',
            'urgency': 2
        },
        {
            'user_id': 7,  # johndoe
            'product_id': 1029,  # Alienware m16 Gaming Laptop
            'complaint_text': 'The laptop fan makes an extremely loud grinding noise after just 10 minutes of gaming. This sounds like a hardware defect and I\'m worried it will damage the system if I continue using it.',
            'urgency': 3
        },
        {
            'user_id': 18,  # customer_test
            'product_id': 3,  # AirPods Pro 2nd Gen
            'complaint_text': 'The AirPods Pro disconnect randomly from my iPhone during calls. I\'ve missed important business calls because of this issue. The firmware is up to date but the problem persists.',
            'urgency': 3
        },
        {
            'user_id': 17,  # mtest1
            'product_id': 1067,  # Amazon Echo Studio
            'complaint_text': 'The Echo Studio speaker keeps losing connection to my WiFi network every few hours. I\'ve tried resetting it multiple times but the issue continues. This makes the smart speaker completely unreliable.',
            'urgency': 2
        },
        {
            'user_id': 7,  # johndoe
            'product_id': 1061,  # Apple iPad Air 5th Gen
            'complaint_text': 'The iPad arrived with visible scratches on the screen right out of the box. This is clearly not a new product as advertised. I paid for a brand new device, not a refurbished one!',
            'urgency': 4
        },
        {
            'user_id': 18,  # customer_test
            'product_id': 1070,  # Away Carry-On Suitcase
            'complaint_text': 'The suitcase wheel broke off during my first trip! The wheel just came apart and now I can\'t roll the suitcase properly. This is supposed to be premium luggage but it\'s very poorly made.',
            'urgency': 4
        },
        {
            'user_id': 17,  # mtest1
            'product_id': 1059,  # BaBylissPRO Nano Titanium Straightening Iron
            'complaint_text': 'The hair straightener doesn\'t heat up properly. It only reaches about half the temperature it should, making it completely useless for styling hair. I\'ve tried different outlets but the problem is the device itself.',
            'urgency': 2
        },
        {
            'user_id': 7,  # johndoe
            'product_id': 1015,  # AirPods Pro 2nd Gen (duplicate)
            'complaint_text': 'The charging case for my AirPods Pro won\'t hold a charge. It dies within hours even when not in use. I\'ve only had these for 3 weeks and the battery life is already terrible.',
            'urgency': 3
        }
    ]

    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Get merchant_id for testmerchant2
        cursor.execute("SELECT id FROM users WHERE username = 'testmerchant2'")
        merchant_result = cursor.fetchone()
        merchant_id = merchant_result[0] if merchant_result else 15

        print(f"Adding 10 unsolved complaints...")

        added_count = 0
        for i, complaint in enumerate(complaints_data, 1):
            # Generate UUID for complaint
            complaint_uuid = str(uuid.uuid4())

            # Generate created_at timestamp (within last 7 days)
            days_ago = random.randint(0, 7)
            hours_ago = random.randint(0, 23)
            created_at = datetime.now() - timedelta(days=days_ago, hours=hours_ago)

            # Insert complaint
            cursor.execute("""
                INSERT INTO complaints
                (user_id, product_id, merchant_id, complaint_text, status, uuid, score, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'pending', ?, ?, ?, ?)
            """, (
                complaint['user_id'],
                complaint['product_id'],
                merchant_id,
                complaint['complaint_text'],
                complaint_uuid,
                complaint['urgency'],  # Using urgency as initial score
                created_at.strftime('%Y-%m-%d %H:%M:%S'),
                created_at.strftime('%Y-%m-%d %H:%M:%S')
            ))

            added_count += 1
            print(f"✅ Added complaint {i}: User {complaint['user_id']} - Product {complaint['product_id']}")

        # Commit the transaction
        conn.commit()
        conn.close()

        print(f"\n🎉 Successfully added {added_count} unsolved complaints to the database!")

        # Verify the addition
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM complaints WHERE status = 'pending'")
        total_pending = cursor.fetchone()[0]
        conn.close()

        print(f"📊 Total pending complaints in database: {total_pending}")

    except Exception as e:
        print(f"❌ Error adding complaints: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()

if __name__ == "__main__":
    add_test_complaints()
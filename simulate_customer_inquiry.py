#!/usr/bin/env python3
"""
Simulate a real customer inquiring about logistics to a merchant
"""

import sys
import os
import time
import requests
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_customer_logistics_inquiry():
    """Test complete customer logistics inquiry flow"""
    print("🛒 Real Customer Logistics Inquiry Test")
    print("=" * 50)

    base_url = "http://localhost:8000"

    try:
        # First, let's check if server is running
        health_response = requests.get(f"{base_url}/health", timeout=5)
        if health_response.status_code != 200:
            print("❌ Server is not responding")
            return

        print("✅ Server is running")

        # Test the logistics service directly
        from logistics_service import get_logistics_service
        from app import send_message
        import sqlite3

        # Get test user IDs
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, username FROM users WHERE username IN ('testcustomer', 'testmerchant')")
        users = cursor.fetchall()
        conn.close()

        customer_id = next(u[0] for u in users if u[1] == 'testcustomer')
        merchant_id = next(u[0] for u in users if u[1] == 'testmerchant')

        print(f"👤 Customer ID: {customer_id}, Merchant ID: {merchant_id}")

        # Get current logistics data
        logistics_service = get_logistics_service()
        logistics_data = logistics_service.get_customer_logistics(customer_id, merchant_id)

        print(f"\n📦 Customer has {len(logistics_data)} active orders:")
        for order in logistics_data:
            print(f"  • {order['order_id']}: {order['product_name']} - {order['status']}")
            print(f"    Carrier: {order['carrier']}, Expected: {order.get('estimated_delivery_formatted', 'Unknown')}")

        # Simulate customer inquiry scenarios
        test_inquiries = [
            "Where is my order?",
            "Is anything coming today?",
            "When will ORD-2025-A1B2 arrive?",
            "Can you track my package FDX789456123?"
        ]

        print(f"\n💬 Testing customer inquiries...")

        for inquiry in test_inquiries:
            print(f"\n--- Customer asks: '{inquiry}' ---")

            # Simulate logistics response generation
            response = logistics_service.generate_logistics_response(inquiry, logistics_data)
            print(f"🤖 System response:")
            print(f"   {response}")

        # Test the full flow by sending a message (this may have DB locking issues, but let's try)
        print(f"\n🔄 Testing complete message flow...")

        # Clear old messages to ensure 5-minute window
        try:
            conn = sqlite3.connect('ecommerce.db')
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM delivery_message_analysis
                WHERE created_at < datetime('now', '-10 minutes')
            """)
            conn.commit()
            conn.close()
            print("🧹 Cleared old analysis records")
        except Exception as e:
            print(f"⚠️ Could not clear old records: {e}")

        # Send a delivery inquiry message
        try:
            success, result = send_message(customer_id, merchant_id, "Where is my order?")
            if success:
                print(f"✅ Message sent (ID: {result['message_id']})")
                print("🎯 System should now:")
                print("   1. Detect this as a delivery issue")
                print("   2. Search logistics data")
                print("   3. Generate AI response")
                print("   4. Send automatic reply")
            else:
                print(f"❌ Message failed: {result}")

        except Exception as e:
            print(f"❌ Error in message flow: {e}")

        # Check delivery analysis results
        print(f"\n📊 Checking delivery analysis results...")
        try:
            conn = sqlite3.connect('ecommerce.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute("""
                SELECT dma.*, cm.message_text
                FROM delivery_message_analysis dma
                JOIN chat_messages cm ON dma.message_id = cm.id
                ORDER BY dma.created_at DESC
                LIMIT 3
            """)

            analyses = cursor.fetchall()
            for analysis in analyses:
                print(f"  • Message: '{analysis['message_text']}'")
                print(f"    Is delivery issue: {bool(analysis['is_delivery_issue'])}")
                print(f"    Confidence: {analysis['confidence']:.2f}")
                print(f"    Reasoning: {analysis['reasoning']}")

            conn.close()

        except Exception as e:
            print(f"❌ Error checking analysis: {e}")

        print(f"\n🎉 Customer logistics inquiry test complete!")

    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Please make sure the Flask app is running on localhost:8000")
    except Exception as e:
        print(f"❌ Test error: {e}")

if __name__ == "__main__":
    test_customer_logistics_inquiry()
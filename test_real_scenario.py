#!/usr/bin/env python3
"""
Real-world scenario test for the intelligent customer service system
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import sqlite3
from datetime import datetime, timedelta
from app import send_message

def get_test_users():
    """Get test users"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("SELECT id, username FROM users WHERE username IN ('testcustomer', 'testmerchant')")
        users = cursor.fetchall()
        conn.close()

        customer_id = next(u[0] for u in users if u[1] == 'testcustomer')
        merchant_id = next(u[0] for u in users if u[1] == 'testmerchant')

        return customer_id, merchant_id

    except Exception as e:
        print(f"Error getting test users: {e}")
        return None, None

def test_real_scenario():
    """Test real customer service scenario"""
    print("🎭 Real Customer Service Scenario Test")
    print("=" * 50)

    customer_id, merchant_id = get_test_users()
    if not customer_id or not merchant_id:
        print("❌ Could not get test users")
        return

    # Scenario 1: Customer asks about delivery
    print("\n📦 SCENARIO 1: Customer asks about delivery")
    print("Customer: 'Where is my order?'")

    try:
        success, result = send_message(customer_id, merchant_id, "Where is my order?")
        if success:
            print("✅ Message sent successfully")
            print("🤖 System should: Detect delivery issue + Send automatic logistics response")

            # Wait a moment for processing
            time.sleep(1)

            # Check what messages were sent
            conn = sqlite3.connect('ecommerce.db')
            cursor = conn.cursor()

            cursor.execute("""
                SELECT cm.message_text, u.username as sender
                FROM chat_messages cm
                JOIN users u ON cm.sender_id = u.id
                WHERE (cm.sender_id = ? AND cm.receiver_id = ?) OR (cm.sender_id = ? AND cm.receiver_id = ?)
                ORDER BY cm.created_at DESC
                LIMIT 3
            """, (customer_id, merchant_id, merchant_id, customer_id))

            messages = cursor.fetchall()
            print("\n📋 Recent messages:")
            for msg_text, sender in reversed(messages):
                print(f"  {sender}: '{msg_text}'")

            conn.close()

        else:
            print(f"❌ Failed to send message: {result}")

    except Exception as e:
        print(f"❌ Error in scenario 1: {e}")

    # Wait a bit before next scenario
    time.sleep(2)

    # Scenario 2: Customer asks about product quality (should trigger human agent)
    print("\n🛍️  SCENARIO 2: Customer asks about product quality")
    print("Customer: 'What's the material of this product?'")

    try:
        success, result = send_message(customer_id, merchant_id, "What's the material of this product?")
        if success:
            print("✅ Message sent successfully")
            print("🤖 System should: Detect non-delivery issue + Connect to human agent")

            # Wait for processing
            time.sleep(1)

            # Check for service tickets
            conn = sqlite3.connect('ecommerce.db')
            cursor = conn.cursor()

            cursor.execute("""
                SELECT ticket_type, status, requires_human_agent, created_at
                FROM customer_service_tickets
                ORDER BY created_at DESC
                LIMIT 3
            """)

            tickets = cursor.fetchall()
            print("\n📋 Recent service tickets:")
            for ticket_type, status, requires_human, created_at in tickets:
                print(f"  Type: {ticket_type}, Status: {status}, Human: {bool(requires_human)}")

            conn.close()

        else:
            print(f"❌ Failed to send message: {result}")

    except Exception as e:
        print(f"❌ Error in scenario 2: {e}")

def display_logistics_info():
    """Display current logistics information"""
    print("\n📦 Current Logistics Information")
    print("=" * 30)

    try:
        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT lt.order_id, p.name as product_name, lt.status, lt.carrier,
                   lt.estimated_delivery, lt.current_location
            FROM logistics_tracking lt
            JOIN products p ON lt.product_id = p.id
            ORDER BY lt.estimated_delivery ASC
        """)

        records = cursor.fetchall()
        for record in records:
            print(f"\n📋 Order {record['order_id']}:")
            print(f"  Product: {record['product_name']}")
            print(f"  Status: {record['status']}")
            print(f"  Carrier: {record['carrier'] or 'Not assigned'}")
            print(f"  Expected: {record['estimated_delivery'] or 'Not set'}")
            print(f"  Location: {record['current_location'] or 'Unknown'}")

        conn.close()

    except Exception as e:
        print(f"❌ Error displaying logistics: {e}")

def show_system_statistics():
    """Show system statistics"""
    print("\n📊 System Statistics")
    print("=" * 20)

    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Count messages
        cursor.execute("SELECT COUNT(*) FROM chat_messages")
        msg_count = cursor.fetchone()[0]
        print(f"💬 Total chat messages: {msg_count}")

        # Count delivery analyses
        cursor.execute("SELECT COUNT(*) FROM delivery_message_analysis")
        analysis_count = cursor.fetchone()[0]
        print(f"🔍 Delivery analyses: {analysis_count}")

        # Count service tickets
        cursor.execute("SELECT COUNT(*) FROM customer_service_tickets")
        ticket_count = cursor.fetchone()[0]
        print(f"🎫 Service tickets: {ticket_count}")

        # Count logistics records
        cursor.execute("SELECT COUNT(*) FROM logistics_tracking")
        logistics_count = cursor.fetchone()[0]
        print(f"📦 Logistics records: {logistics_count}")

        conn.close()

    except Exception as e:
        print(f"❌ Error getting statistics: {e}")

if __name__ == "__main__":
    print("🚀 Real-World Customer Service Test")

    # Show system status
    show_system_statistics()
    display_logistics_info()

    # Run scenarios
    test_real_scenario()

    print("\n🎉 Real-World Test Complete!")
    print("\n💡 What the system does:")
    print("1️⃣ Detects if message is about delivery (first 5 minutes)")
    print("2️⃣ If delivery: searches logistics + generates AI response")
    print("3️⃣ If not delivery: connects to human agent automatically")
    print("4️⃣ Creates service tickets for tracking")
    print("5️⃣ Handles follow-up emotions intelligently")
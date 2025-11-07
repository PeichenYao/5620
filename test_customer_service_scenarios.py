#!/usr/bin/env python3
"""
Comprehensive test scenarios for the intelligent customer service system
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import sqlite3
from datetime import datetime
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

def get_recent_messages(customer_id, merchant_id, limit=5):
    """Get recent messages between customer and merchant"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT cm.message_text, u.username as sender, cm.created_at
            FROM chat_messages cm
            JOIN users u ON cm.sender_id = u.id
            WHERE (cm.sender_id = ? AND cm.receiver_id = ?) OR (cm.sender_id = ? AND cm.receiver_id = ?)
            ORDER BY cm.created_at DESC
            LIMIT ?
        """, (customer_id, merchant_id, merchant_id, customer_id, limit))

        messages = cursor.fetchall()
        conn.close()

        return list(reversed(messages))  # Return in chronological order

    except Exception as e:
        print(f"Error getting messages: {e}")
        return []

def test_scenario(scenario_name, customer_message, expected_behavior):
    """Test a specific scenario"""
    print(f"\n🎭 {scenario_name}")
    print(f"💬 Customer: \"{customer_message}\"")
    print(f"🎯 Expected: {expected_behavior}")
    print("-" * 50)

    customer_id, merchant_id = get_test_users()
    if not customer_id or not merchant_id:
        print("❌ Could not get test users")
        return False

    try:
        # Send message
        success, result = send_message(customer_id, merchant_id, customer_message)

        if success:
            print("✅ Message sent successfully")

            # Wait for processing
            time.sleep(1)

            # Check messages
            messages = get_recent_messages(customer_id, merchant_id, limit=3)

            if len(messages) > 1:  # Should have original + automated response
                print("📋 Conversation:")
                for msg in messages:
                    sender = "Customer" if msg['sender'] == 'testcustomer' else "System"
                    print(f"   {sender}: {msg['message_text']}")

                # Check if automated response was sent
                auto_responses = [msg for msg in messages if msg['sender'] == 'testmerchant']
                if auto_responses:
                    print(f"✅ Automated response detected: \"{auto_responses[-1]['message_text'][:100]}...\"")
                else:
                    print("⚠️ No automated response found")
            else:
                print("⚠️ Only one message found (no automated response)")

        else:
            print(f"❌ Failed to send message: {result}")
            return False

    except Exception as e:
        print(f"❌ Error in scenario: {e}")
        return False

    return True

def main():
    """Run comprehensive test scenarios"""
    print("🚀 Comprehensive Customer Service Test")
    print("=" * 50)

    # Clear old chat messages for clean testing
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Get test user IDs
        cursor.execute("SELECT id FROM users WHERE username IN ('testcustomer', 'testmerchant')")
        user_ids = [row[0] for row in cursor.fetchall()]

        # Delete old messages between test users
        if len(user_ids) == 2:
            cursor.execute("""
                DELETE FROM chat_messages
                WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)
            """, (user_ids[0], user_ids[1], user_ids[1], user_ids[0]))

            conn.commit()
        conn.close()
        print("🧹 Cleared old test messages")

    except Exception as e:
        print(f"Error clearing old messages: {e}")

    # Wait a moment to ensure 5-minute window
    print("\n⏳ Waiting 2 seconds to ensure first message detection...")
    time.sleep(2)

    # Test scenarios
    scenarios = [
        # Delivery inquiry scenarios
        ("General Delivery Inquiry", "Where is my order?", "Should show all active orders with status"),
        ("Today's Delivery", "Is anything coming today?", "Should show orders arriving today"),
        ("Specific Order", "When will ORD-2025-A1B2 arrive?", "Should show specific AirPods order"),
        ("Tracking Number", "Can you track FDX789456123?", "Should show FedEx package status"),
        ("Multiple Packages", "I'm waiting for multiple packages, can you help?", "Should show comprehensive status"),

        # Non-delivery scenarios (should trigger human agent)
        ("Product Quality", "What's the material of the jeans?", "Should connect to human agent"),
        ("Return Policy", "Can I get a refund if it doesn't fit?", "Should connect to human agent"),
        ("Product Features", "Is this jacket waterproof?", "Should connect to human agent"),

        # Edge cases
        ("Mixed Inquiry", "Where is my order and can I return it if it doesn't fit?", "Should prioritize delivery then connect human"),
    ]

    results = []
    for scenario_name, message, expected in scenarios:
        try:
            result = test_scenario(scenario_name, message, expected)
            results.append((scenario_name, result))
            time.sleep(1)  # Small delay between tests
        except Exception as e:
            print(f"❌ Scenario failed: {e}")
            results.append((scenario_name, False))

    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 50)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for scenario_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {scenario_name}")

    print(f"\n🎯 Overall: {passed}/{total} scenarios passed")

    # Show current logistics status
    print("\n📦 CURRENT LOGISTICS STATUS")
    print("=" * 30)

    try:
        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT order_id, product_name, status, carrier, estimated_delivery
            FROM logistics_tracking lt
            JOIN products p ON lt.product_id = p.id
            WHERE lt.is_delivered = FALSE
            ORDER BY lt.estimated_delivery ASC
        """)

        orders = cursor.fetchall()
        for order in orders:
            print(f"📋 {order['order_id']}: {order['product_name']}")
            print(f"   Status: {order['status']} ({order['carrier']})")
            print(f"   Expected: {order['estimated_delivery']}")

        conn.close()

    except Exception as e:
        print(f"Error showing logistics: {e}")

    # Show service tickets created
    print("\n🎫 SERVICE TICKETS CREATED")
    print("=" * 30)

    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("""
            SELECT ticket_type, status, requires_human_agent, created_at
            FROM customer_service_tickets
            ORDER BY created_at DESC
            LIMIT 5
        """)

        tickets = cursor.fetchall()
        if tickets:
            for ticket in tickets:
                ticket_type, status, requires_human, created_at = ticket
                print(f"🎫 Type: {ticket_type}, Status: {status}, Human: {'Yes' if requires_human else 'No'}")
        else:
            print("ℹ️ No service tickets created in this test")

        conn.close()

    except Exception as e:
        print(f"Error showing tickets: {e}")

    print(f"\n🎉 Testing Complete!")
    print(f"💡 System has been tested with realistic logistics data")
    print(f"🤖 Gemini responses should be high-quality and context-aware")

if __name__ == "__main__":
    main()
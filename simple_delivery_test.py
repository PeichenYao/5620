#!/usr/bin/env python3
"""
Simple test for delivery detection using direct function calls
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import sqlite3
from datetime import datetime
from delivery_detection_service import get_delivery_detection_service

def create_test_users():
    """Create test users in the database"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Check if test users already exist
        cursor.execute("SELECT id FROM users WHERE username IN ('testcustomer', 'testmerchant')")
        existing_users = cursor.fetchall()

        if existing_users:
            print("Test users already exist")
            # Get existing user IDs
            cursor.execute("SELECT id, username FROM users WHERE username IN ('testcustomer', 'testmerchant')")
            users = cursor.fetchall()
            try:
                customer_id = next(u[0] for u in users if u[1] == 'testcustomer')
                merchant_id = next(u[0] for u in users if u[1] == 'testmerchant')
            except StopIteration:
                print("Some test users not found, creating them...")
                # Create missing users
                cursor.execute("SELECT username FROM users WHERE username IN ('testcustomer', 'testmerchant')")
                existing_usernames = [u[0] for u in cursor.fetchall()]

                if 'testcustomer' not in existing_usernames:
                    cursor.execute("""
                        INSERT INTO users (email, username, password_hash, first_name, user_type, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, ('testcustomer@local.com', 'testcustomer', 'hashed_pass', 'Test Customer', 'customer', datetime.utcnow(), datetime.utcnow()))
                    customer_id = cursor.lastrowid
                else:
                    cursor.execute("SELECT id FROM users WHERE username = 'testcustomer'")
                    customer_id = cursor.fetchone()[0]

                if 'testmerchant' not in existing_usernames:
                    cursor.execute("""
                        INSERT INTO users (email, username, password_hash, first_name, user_type, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, ('testmerchant@local.com', 'testmerchant', 'hashed_pass', 'Test Merchant', 'merchant', datetime.utcnow(), datetime.utcnow()))
                    merchant_id = cursor.lastrowid
                else:
                    cursor.execute("SELECT id FROM users WHERE username = 'testmerchant'")
                    merchant_id = cursor.fetchone()[0]
        else:
            # Create test customer
            cursor.execute("""
                INSERT INTO users (email, username, password_hash, first_name, user_type, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, ('testcustomer@local.com', 'testcustomer', 'hashed_pass', 'Test Customer', 'customer', datetime.utcnow(), datetime.utcnow()))
            customer_id = cursor.lastrowid

            # Create test merchant
            cursor.execute("""
                INSERT INTO users (email, username, password_hash, first_name, user_type, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, ('testmerchant@local.com', 'testmerchant', 'hashed_pass', 'Test Merchant', 'merchant', datetime.utcnow(), datetime.utcnow()))
            merchant_id = cursor.lastrowid

        conn.commit()
        conn.close()

        return customer_id, merchant_id

    except Exception as e:
        print(f"Error creating test users: {e}")
        return None, None

def test_message_with_delivery_detection():
    """Test sending messages with delivery detection"""
    print("=== Testing Message Sending with Delivery Detection ===")

    # Get or create test users
    customer_id, merchant_id = create_test_users()

    if not customer_id or not merchant_id:
        print("❌ Failed to create/get test users")
        return

    print(f"Customer ID: {customer_id}, Merchant ID: {merchant_id}")

    # Import the send_message function from app.py
    sys.path.append('.')
    from app import send_message

    # Test messages
    test_messages = [
        ("Where is my order?", True),
        ("What's the quality of this product?", False),
        ("When will my package arrive?", True),
        ("Can I get a refund?", False),
        ("Has my order shipped yet?", True)
    ]

    for message_text, expected_delivery in test_messages:
        print(f"\nTesting message: '{message_text}'")
        print(f"Expected delivery issue: {expected_delivery}")

        try:
            # Send message
            success, result = send_message(customer_id, merchant_id, message_text)

            if success:
                message_id = result.get('message_id')
                print(f"✅ Message sent successfully (ID: {message_id})")

                # Check if delivery analysis was created
                conn = sqlite3.connect('ecommerce.db')
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT is_delivery_issue, confidence, reasoning, analysis_method
                    FROM delivery_message_analysis
                    WHERE message_id = ?
                """, (message_id,))

                analysis = cursor.fetchone()
                conn.close()

                if analysis:
                    is_delivery, confidence, reasoning, method = analysis
                    print(f"Delivery Analysis:")
                    print(f"  Is delivery issue: {bool(is_delivery)}")
                    print(f"  Confidence: {confidence:.2f}")
                    print(f"  Reasoning: {reasoning}")
                    print(f"  Method: {method}")

                    if bool(is_delivery) == expected_delivery:
                        print("✅ Analysis matches expectation")
                    else:
                        print("❌ Analysis doesn't match expectation")
                else:
                    print("❌ No delivery analysis found")

            else:
                print(f"❌ Failed to send message: {result}")

        except Exception as e:
            print(f"❌ Error testing message: {e}")

    print("\n=== Test Complete ===")

def check_delivery_analysis_results():
    """Check existing delivery analysis results"""
    print("\n=== Checking Delivery Analysis Results ===")

    try:
        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT dma.*, cm.message_text, u1.username as sender_name, u2.username as receiver_name
            FROM delivery_message_analysis dma
            JOIN chat_messages cm ON dma.message_id = cm.id
            JOIN users u1 ON dma.sender_id = u1.id
            JOIN users u2 ON dma.receiver_id = u2.id
            ORDER BY dma.created_at DESC
            LIMIT 10
        """)

        results = cursor.fetchall()
        conn.close()

        if not results:
            print("No delivery analysis results found")
            return

        print(f"Found {len(results)} recent delivery analysis results:\n")

        for row in results:
            print(f"Message: '{row['message_text']}'")
            print(f"Sender: {row['sender_name']} -> Receiver: {row['receiver_name']}")
            print(f"First message within 5 min: {bool(row['is_first_message_within_5_minutes'])}")
            print(f"Is delivery issue: {bool(row['is_delivery_issue']) if row['is_delivery_issue'] is not None else 'N/A'}")
            print(f"Confidence: {row['confidence']:.2f}")
            print(f"Reasoning: {row['reasoning']}")
            print(f"Method: {row['analysis_method']}")
            print(f"Created at: {row['created_at']}")
            print("-" * 60)

    except Exception as e:
        print(f"Error checking results: {e}")

if __name__ == "__main__":
    print("Starting Simple Delivery Detection Test...")

    # Run tests
    test_message_with_delivery_detection()
    check_delivery_analysis_results()

    print("\n🎉 Simple test completed!")
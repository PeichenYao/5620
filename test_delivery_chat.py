#!/usr/bin/env python3
"""
End-to-end test for delivery detection in chat system
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000"

def test_delivery_detection_via_api():
    """Test delivery detection through the chat API"""
    print("=== Testing Delivery Detection via Chat API ===")

    # Create test users (customer and merchant)
    try:
        # Register customer
        customer_data = {
            "username": f"testcustomer{int(time.time())}",
            "password": "testpass123",
            "user_type": "customer"
        }
        response = requests.post(f"{BASE_URL}/api/register", json=customer_data)
        print(f"Customer registration: {response.status_code}")

        # Register merchant
        merchant_data = {
            "username": f"testmerchant{int(time.time())}",
            "password": "testpass123",
            "user_type": "merchant"
        }
        response = requests.post(f"{BASE_URL}/api/register", json=merchant_data)
        print(f"Merchant registration: {response.status_code}")

        # Login as customer
        login_data = {
            "username": customer_data["username"],
            "password": customer_data["password"]
        }
        response = requests.post(f"{BASE_URL}/api/login", json=login_data)

        if response.status_code == 200:
            customer_session = response.cookies
            print("✅ Customer login successful")
        else:
            print(f"❌ Customer login failed: {response.text}")
            return

        # Login as merchant
        login_data = {
            "username": merchant_data["username"],
            "password": merchant_data["password"]
        }
        response = requests.post(f"{BASE_URL}/api/login", json=login_data)

        if response.status_code == 200:
            merchant_session = response.cookies
            print("✅ Merchant login successful")
        else:
            print(f"❌ Merchant login failed: {response.text}")
            return

        # Get merchant user ID
        response = requests.get(f"{BASE_URL}/api/me", cookies=merchant_session)
        if response.status_code == 200:
            merchant_info = response.json()
            merchant_id = merchant_info['user']['user_id']
            print(f"Merchant ID: {merchant_id}")

        # Test delivery-related messages
        delivery_messages = [
            "Where is my order?",
            "When will my package arrive?",
            "Can I track my delivery?",
            "Has my order shipped yet?"
        ]

        # Test non-delivery messages
        non_delivery_messages = [
            "What's the quality of this product?",
            "Can I get a refund?",
            "Is this item in stock?"
        ]

        print("\n--- Testing Delivery Messages ---")
        for message in delivery_messages:
            chat_data = {
                "receiver_id": merchant_id,
                "message_text": message
            }
            response = requests.post(f"{BASE_URL}/api/chat/send", json=chat_data, cookies=customer_session)

            if response.status_code == 200:
                result = response.json()
                print(f"✅ Delivery message sent: '{message}' (Message ID: {result.get('message_id')})")
            else:
                print(f"❌ Failed to send delivery message: {response.text}")

            time.sleep(1)  # Small delay between messages

        print("\n--- Testing Non-Delivery Messages ---")
        for message in non_delivery_messages:
            chat_data = {
                "receiver_id": merchant_id,
                "message_text": message
            }
            response = requests.post(f"{BASE_URL}/api/chat/send", json=chat_data, cookies=customer_session)

            if response.status_code == 200:
                result = response.json()
                print(f"✅ Non-delivery message sent: '{message}' (Message ID: {result.get('message_id')})")
            else:
                print(f"❌ Failed to send non-delivery message: {response.text}")

            time.sleep(1)  # Small delay between messages

        # Check delivery analysis results
        print("\n--- Checking Delivery Analysis Results ---")
        response = requests.get(f"{BASE_URL}/api/delivery-analysis")

        if response.status_code == 200:
            analysis_results = response.json()
            print(f"Found {analysis_results['total']} delivery analysis results")

            for result in analysis_results['results'][:5]:  # Show last 5 results
                print(f"Message: '{result['message_text']}'")
                print(f"Delivery Issue: {result['is_delivery_issue']}")
                print(f"Confidence: {result['confidence']:.2f}")
                print(f"Reasoning: {result['reasoning']}")
                print(f"Method: {result['analysis_method']}")
                print("-" * 40)
        else:
            print(f"❌ Failed to get delivery analysis: {response.text}")

        print("\n✅ End-to-end test completed!")

    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to the API. Make sure the server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Test error: {e}")

if __name__ == "__main__":
    test_delivery_detection_via_api()
#!/usr/bin/env python3
"""
Test script for delivery detection functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from delivery_detection_service import get_delivery_detection_service
import json

def test_delivery_detection():
    """Test the delivery detection service"""
    print("=== Testing Delivery Detection Service ===")

    service = get_delivery_detection_service()

    # Test messages
    test_messages = [
        ("Where is my order?", True),
        ("How long will delivery take?", True),
        ("What's the quality of this product?", False),
        ("Can I get a refund?", False),
        ("Has my package shipped yet?", True),
        ("What are the features of this phone?", False),
        ("When will I receive my order?", True),
        ("Is this product waterproof?", False),
        ("Track my package please", True),
        ("Payment issue with my order", False)
    ]

    print("\nTesting message analysis:")
    print("-" * 60)

    for message, expected_is_delivery in test_messages:
        print(f"\nMessage: '{message}'")
        print(f"Expected delivery issue: {expected_is_delivery}")

        try:
            result = service.detect_delivery_issue(message)

            is_delivery = result.get('is_delivery_issue', False)
            confidence = result.get('confidence', 0)
            reasoning = result.get('reasoning', '')
            method = result.get('method', 'unknown')

            print(f"Detected delivery issue: {is_delivery}")
            print(f"Confidence: {confidence:.2f}")
            print(f"Reasoning: {reasoning}")
            print(f"Method: {method}")

            # Check if result matches expectation
            if is_delivery == expected_is_delivery:
                print("✅ CORRECT")
            else:
                print("❌ INCORRECT")

        except Exception as e:
            print(f"❌ ERROR: {e}")

        print("-" * 60)

    print("\n=== Delivery Detection Test Complete ===")

def test_first_message_detection():
    """Test the first message detection logic"""
    print("\n=== Testing First Message Detection ===")

    service = get_delivery_detection_service()

    # Test with different user IDs
    test_cases = [
        (1, 2),  # First test
        (1, 2),  # Same users, should not be first message anymore
        (3, 4),  # Different users, should be first message
    ]

    for sender_id, receiver_id in test_cases:
        print(f"\nTesting sender {sender_id} -> receiver {receiver_id}")

        try:
            is_first = service.is_first_message_within_5_minutes(sender_id, receiver_id)
            print(f"Is first message within 5 minutes: {is_first}")
        except Exception as e:
            print(f"❌ ERROR: {e}")

    print("\n=== First Message Detection Test Complete ===")

def test_complete_flow():
    """Test the complete delivery detection flow"""
    print("\n=== Testing Complete Flow ===")

    service = get_delivery_detection_service()

    # Test message
    message = "Where is my package? I ordered it 3 days ago."
    sender_id = 10
    receiver_id = 20

    print(f"Message: '{message}'")
    print(f"Sender: {sender_id}, Receiver: {receiver_id}")

    try:
        result = service.should_analyze_for_delivery(sender_id, receiver_id, message)

        print(f"\nShould analyze: {result['should_analyze']}")
        print(f"Is first message within 5 minutes: {result['is_first_message_within_5_minutes']}")

        if result['delivery_analysis']:
            delivery_data = result['delivery_analysis']
            print(f"Is delivery issue: {delivery_data.get('is_delivery_issue')}")
            print(f"Confidence: {delivery_data.get('confidence', 0):.2f}")
            print(f"Reasoning: {delivery_data.get('reasoning', '')}")
            print(f"Method: {delivery_data.get('method', 'unknown')}")

        print("\n✅ Complete flow test successful!")

    except Exception as e:
        print(f"❌ ERROR in complete flow: {e}")
        import traceback
        traceback.print_exc()

    print("\n=== Complete Flow Test Complete ===")

if __name__ == "__main__":
    print("Starting Delivery Detection Tests...")

    # Run all tests
    test_delivery_detection()
    test_first_message_detection()
    test_complete_flow()

    print("\n🎉 All tests completed!")
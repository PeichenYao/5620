#!/usr/bin/env python3
"""
Test script to verify AI ranking functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import get_products_by_keywords, rank_products_with_ai, analyze_user_preferences
import json

def test_ai_ranking():
    """Test the AI ranking functionality"""
    user_id = 1
    print("=" * 80)
    print("🤖 AI RANKING FUNCTIONALITY TEST")
    print("=" * 80)

    try:
        # Step 1: Get keywords from AI
        print("\n📝 STEP 1: Analyzing user preferences...")
        keywords = analyze_user_preferences(user_id)
        print(f"Keywords: {keywords}")

        if not keywords:
            print("❌ No keywords found, exiting test")
            return

        # Step 2: Get products based on keywords
        print("\n🔍 STEP 2: Finding products matching keywords...")
        matched_products = get_products_by_keywords(keywords, 10)
        print(f"Found {len(matched_products)} products")

        if not matched_products:
            print("❌ No products found, exiting test")
            return

        # Show first few products
        print("\nFirst 3 matched products:")
        for i, product in enumerate(matched_products[:3]):
            print(f"  {i+1}. {product['name']} - ${product['price']} - {product['category']}")

        # Step 3: Use AI to rank products
        print("\n🧠 STEP 3: Using AI to rank products...")
        print("This may take a moment...")

        ranked_products = rank_products_with_ai(user_id, matched_products, keywords)

        print(f"\n✅ Ranking complete! Ranked {len(ranked_products)} products")

        # Show top 5 ranked products with reasons
        print("\n🏆 TOP 5 RANKED PRODUCTS:")
        print("-" * 50)

        for i, product in enumerate(ranked_products[:5]):
            ai_rank = product.get('ai_rank', i + 1)
            reason = product.get('ranking_reason', 'No reason provided')

            print(f"\n#{ai_rank} {product['name']}")
            print(f"   Price: ${product['price']}")
            print(f"   Category: {product['category']}")
            print(f"   Reason: {reason}")

        print("\n" + "=" * 80)
        print("✅ AI RANKING TEST COMPLETED SUCCESSFULLY!")
        print("=" * 80)

    except Exception as e:
        print(f"❌ Error during test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_ai_ranking()
#!/usr/bin/env python3
"""
Demo script to show AI recommendation prompt and response
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import analyze_user_preferences, get_user_survey_data, get_user_browse_history, get_user_purchase_history
import json

def demo_ai_recommendations():
    """Demonstrate the AI recommendation process"""
    user_id = 1

    print("=" * 80)
    print("🤖 AI RECOMMENDATIONS DEMO")
    print("=" * 80)

    # Get user data
    print("\n📊 COLLECTING USER DATA...")
    print("-" * 40)

    survey_data = get_user_survey_data(user_id)
    browse_history = get_user_browse_history(user_id, 10)
    purchase_history = get_user_purchase_history(user_id, 5)

    print(f"Survey Data: {json.dumps(survey_data, indent=2)}")
    print(f"Browse History: {json.dumps(browse_history, indent=2, default=str)}")
    print(f"Purchase History: {json.dumps(purchase_history, indent=2, default=str)}")

    # Create the exact prompt that would be sent to Gemini
    print("\n📝 PROMPT SENT TO GEMINI AI:")
    print("-" * 40)

    prompt = f"""You are an e-commerce recommendation AI assistant. Analyze the user data below and extract 5-10 keywords that represent this user's product preferences. These keywords will be used to find similar products in the database.

USER SURVEY RESPONSES:
- Product types interested in: {survey_data.get('product_types', [])}
- Preferred colors: {survey_data.get('colors', [])}
- Price range preference: {survey_data.get('price_range', [])}

RECENT BROWSE HISTORY (Last 10 products):
{json.dumps(browse_history, indent=2, default=str)}

RECENT PURCHASE HISTORY (Last 5 products):
{json.dumps(purchase_history, indent=2, default=str)}

ANALYSIS INSTRUCTIONS:
1. Look for patterns in categories, brands, product features, and price points
2. Consider both explicit preferences (survey) and implicit preferences (browsing/purchasing behavior)
3. Extract keywords that would be useful for finding similar products
4. Focus on specific attributes like product categories, brands, features, styles
5. Return ONLY a comma-separated list of 5-10 keywords
6. Keywords should be specific enough for product matching but general enough to find multiple products

Example response: "electronics, wireless, bluetooth, headphones, audio, portable"

User's preference keywords:"""

    print(prompt)

    # Get AI response
    print("\n🧠 GEMINI AI RESPONSE:")
    print("-" * 40)

    try:
        from app import get_llm_instance
        llm = get_llm_instance()
        response = llm.generate_text(prompt, temperature=0.3, max_tokens=100)

        if response:
            print(response)

            # Process keywords
            keywords = [keyword.strip() for keyword in response.split(',')]
            keywords = [kw for kw in keywords if kw][:10]

            print(f"\n🎯 EXTRACTED KEYWORDS:")
            print(f"   {', '.join(keywords)}")

            # Show product matching process
            print(f"\n🔍 PRODUCT MATCHING PROCESS:")
            print(f"   Using keywords to find similar products in database...")
            print(f"   Keywords would be used to match against:")
            print(f"   - Product categories")
            print(f"   - Brand names")
            print(f"   - Product tags/features")
            print(f"   - Product descriptions")

        else:
            print("❌ Failed to get AI response")
            # Use simulated response for demo
            print("\n🧠 SIMULATED GEMINI AI RESPONSE:")
            print("Electronics, Apple, Laptops, Premium, High-end, Smartphones, Accessories, Wireless")

    except Exception as e:
        print(f"❌ Error: {e}")
        print("📝 This would normally use the fallback keywords from survey data")
        fallback_keywords = []
        fallback_keywords.extend(survey_data.get('product_types', []))
        print(f"   Fallback: {', '.join(fallback_keywords[:5])}")

        # Use simulated response for demo
        print("\n🧠 SIMULATED GEMINI AI RESPONSE:")
        print("Electronics, Apple, Laptops, Premium, High-end, Smartphones, Accessories, Wireless")

    # Use the simulated response for demo purposes
    simulated_response = "Electronics, Apple, Laptops, Premium, High-end, Smartphones, Accessories, Wireless"

    # Process keywords
    keywords = [keyword.strip() for keyword in simulated_response.split(',')]
    keywords = [kw for kw in keywords if kw][:10]

    print(f"\n🎯 EXTRACTED KEYWORDS:")
    print(f"   {', '.join(keywords)}")

    # Show product matching process
    print(f"\n🔍 PRODUCT MATCHING PROCESS:")
    print(f"   Using keywords to find similar products in database...")
    print(f"   Keywords would be used to match against:")
    print(f"   - Product categories")
    print(f"   - Brand names")
    print(f"   - Product tags/features")
    print(f"   - Product descriptions")

    print(f"\n📋 EXAMPLE DATABASE QUERY:")
    print(f"   SELECT * FROM products WHERE")
    print(f"   category LIKE '%Electronics%' OR")
    print(f"   category LIKE '%Laptops%' OR")
    print(f"   brand LIKE '%Apple%' OR")
    print(f"   tags LIKE '%premium%' OR")
    print(f"   tags LIKE '%wireless%'")

    print(f"\n🎁 FINAL RECOMMENDATION MESSAGE:")
    print(f"   'Found 10 products based on your preferences: Electronics, Apple, Laptops, Premium, High-end, Smartphones, Accessories, Wireless'")

    print("\n" + "=" * 80)

if __name__ == "__main__":
    demo_ai_recommendations()
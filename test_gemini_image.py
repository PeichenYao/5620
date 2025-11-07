#!/usr/bin/env python3
"""
Test script to upload images to Gemini and get analysis results.
This script can test both template-based and direct analysis methods.
"""

import base64
import json
import sys
import os
from llm_module import get_llm_instance
from image_search_service import get_image_search_service

def convert_image_to_base64(image_path):
    """Convert an image file to base64 data URL"""
    try:
        with open(image_path, 'rb') as f:
            image_data = f.read()

        # Determine image format from file extension
        ext = os.path.splitext(image_path)[1].lower()
        if ext == '.png':
            mime_type = 'image/png'
        elif ext in ['.jpg', '.jpeg']:
            mime_type = 'image/jpeg'
        elif ext == '.gif':
            mime_type = 'image/gif'
        elif ext == '.webp':
            mime_type = 'image/webp'
        else:
            mime_type = 'image/jpeg'  # Default

        base64_image = base64.b64encode(image_data).decode('utf-8')
        data_url = f'data:{mime_type};base64,{base64_image}'

        print(f"✅ Image loaded: {os.path.basename(image_path)}")
        print(f"   Size: {len(image_data):,} bytes")
        print(f"   Base64 length: {len(base64_image):,} characters")
        print(f"   Format: {mime_type}")

        return data_url, len(image_data)

    except FileNotFoundError:
        print(f"❌ Error: File '{image_path}' not found")
        return None, 0
    except Exception as e:
        print(f"❌ Error reading image: {e}")
        return None, 0

def test_direct_gemini_analysis(image_path):
    """Test direct Gemini analysis without templates"""
    print(f"\n{'='*60}")
    print(f"🔍 Testing Direct Gemini Analysis")
    print(f"{'='*60}")

    data_url, file_size = convert_image_to_base64(image_path)
    if not data_url:
        return False

    # Create comprehensive prompt for direct analysis
    prompt = f"""Please analyze this image in detail and provide comprehensive information:

1. OBJECT IDENTIFICATION:
   What is the main subject/object/animal in this image?

2. COLORS:
   What are the main colors present? List them in order of prominence.

3. MATERIALS/TEXTURES:
   What materials or textures can you identify?

4. KEY FEATURES:
   What are the most notable characteristics or features?

5. STYLE/APPEARANCE:
   How would you describe the overall style or appearance?

6. ENVIRONMENT/CONTEXT:
   What is the setting or background like?

7. MOOD/EXPRESSION:
   What mood or expression does the subject convey?

8. ADDITIONAL OBSERVATIONS:
   Any other interesting details you notice?

Image data: {data_url}

Please provide a detailed, natural language analysis of everything you observe in this image."""

    print(f"\n📤 Sending request to Gemini...")

    try:
        llm = get_llm_instance()
        response = llm.generate_text(
            prompt,
            temperature=0.3,
            max_tokens=1500
        )

        if response:
            print(f"\n🎯 Gemini Analysis Results:")
            print(f"{'-'*50}")
            print(response)
            print(f"{'-'*50}")
            return True
        else:
            print("❌ No response received from Gemini")
            return False

    except Exception as e:
        print(f"❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_template_based_analysis(image_path):
    """Test template-based image analysis (e-commerce focused)"""
    print(f"\n{'='*60}")
    print(f"🛍️  Testing Template-Based Analysis (E-commerce)")
    print(f"{'='*60}")

    data_url, file_size = convert_image_to_base64(image_path)
    if not data_url:
        return False

    print(f"\n📤 Processing with image search service...")

    try:
        search_service = get_image_search_service()
        result = search_service.image_search(data_url)

        if result['success']:
            print(f"\n🎯 Template Analysis Results:")
            print(f"{'-'*50}")

            # Display image features
            if 'image_features' in result:
                features = result['image_features']
                print(f"📱 Product Type: {features.get('product_type', 'N/A')}")
                print(f"🎨 Main Colors: {features.get('main_colors', [])}")
                print(f"🔧 Material: {features.get('material', 'N/A')}")
                print(f"⭐ Key Features: {features.get('key_features', [])}")
                print(f"🎭 Style: {features.get('style', 'N/A')}")
                print(f"🔍 Search Keywords: {features.get('search_keywords', [])}")

            # Display search results
            if 'results' in result and result['results']:
                print(f"\n📦 Found {len(result['results'])} matching products:")
                for i, product_result in enumerate(result['results'][:5], 1):
                    product = product_result.get('product', {})
                    score = product_result.get('score', 0) * 100
                    reasoning = product_result.get('reasoning', '')
                    print(f"   {i}. {product.get('name', 'Unknown')} - Match: {score:.0f}%")
                    if reasoning:
                        print(f"      💭 {reasoning[:100]}...")
            else:
                print(f"\n📦 No matching products found")

            # Display additional info
            if 'key_factors' in result and result['key_factors']:
                print(f"\n🎯 Key Factors: {result['key_factors']}")

            if 'search_strategy' in result:
                print(f"🔍 Search Strategy: {result['search_strategy']}")

            print(f"{'-'*50}")
            return True
        else:
            print(f"❌ Template analysis failed: {result.get('message', 'Unknown error')}")
            return False

    except Exception as e:
        print(f"❌ Error during template analysis: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    print("🧪 Gemini Image Analysis Test Tool")
    print("=" * 60)

    if len(sys.argv) < 2:
        print("Usage: python test_gemini_image.py <image_path> [test_type]")
        print("\nAvailable test types:")
        print("  direct     - Direct Gemini analysis (default)")
        print("  template   - Template-based e-commerce analysis")
        print("  both       - Run both tests")
        print("\nExamples:")
        print("  python test_gemini_image.py images/phone.png direct")
        print("  python test_gemini_image.py images/cat.jpg template")
        print("  python test_gemini_image.py images/dog.jpg both")
        return

    image_path = sys.argv[1]
    test_type = sys.argv[2].lower() if len(sys.argv) > 2 else 'direct'

    # Check if image file exists
    if not os.path.exists(image_path):
        print(f"❌ Error: Image file '{image_path}' not found")
        return

    print(f"📁 Testing image: {image_path}")
    print(f"🧪 Test type: {test_type}")

    success = False

    if test_type in ['direct', 'both']:
        success |= test_direct_gemini_analysis(image_path)

    if test_type in ['template', 'both']:
        success |= test_template_based_analysis(image_path)

    print(f"\n{'='*60}")
    if success:
        print("✅ Test completed successfully!")
    else:
        print("❌ Test failed!")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
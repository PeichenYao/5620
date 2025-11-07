"""
Backup of the original analyze_image function that returns fake data.
This file is for reference and can be deleted after the fix is confirmed working.
Date: 2025-10-31
"""

import json
import os
import re
from flask import jsonify, request, session


def original_analyze_image():
    """Original analyze_image function - BACKUP VERSION"""
    if 'user_id' not in session or session.get('user_type') != 'merchant':
        return jsonify({
            'success': False,
            'error': 'Unauthorized'
        }), 401

    try:
        data = request.get_json()
        if not data or 'image_data' not in data:
            return jsonify({
                'success': False,
                'error': 'Image data is required'
            }), 400

        image_data = data['image_data']

        # Import OpenAI for vision capabilities
        try:
            from openai import OpenAI
            # Test OpenAI import
        except ImportError:
            print("OpenAI not available, falling back to simulated data")
            # Fallback to simulated data if OpenAI is not available
            simulated_features = {
                "material": "premium leather",
                "type": "bifold wallet",
                "features": "multiple card slots, bill compartment, RFID protection",
                "color": "brown",
                "style": "classic formal",
                "condition": "new"
            }
            return jsonify({
                'success': True,
                'features': simulated_features
            })

        # Initialize OpenAI client using existing API key
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv('LLM_API_KEY', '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')
        )

        # Create structured prompt for image analysis
        analysis_prompt = """Please analyze this product image and provide detailed information about it.
Then extract the features into a JSON format with this exact structure:
{
    "material": "primary material (e.g., leather, cotton, plastic, metal, fabric)",
    "type": "product type (e.g., bifold wallet, smartphone case, dress, shoes, electronics)",
    "features": "key features list (e.g., multiple card slots, wireless charging, floral pattern, waterproof)",
    "color": "primary color(s) visible in the image",
    "style": "overall style (e.g., casual, formal, modern, vintage, sporty)",
    "condition": "apparent condition (e.g., new, good quality, used)"
}

Focus on materials, design elements, functionality, and visual characteristics that would be important for product description and searchability. Be specific and detailed in your analysis."""

        # Send image to vision model
        completion = client.chat.completions.create(
            model="google/gemini-2.5-flash-image",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": analysis_prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_data
                            }
                        }
                    ]
                }
            ],
            max_tokens=800,
            temperature=0.3
        )

        # Extract and parse the JSON from the response
        response_text = completion.choices[0].message.content
        print(f"AI Vision Response: {response_text}")  # Debug output

        # Try to find JSON in the response
        json_match = re.search(r'\{[^{}]*\}', response_text)

        if json_match:
            try:
                features = json.loads(json_match.group())
            except json.JSONDecodeError:
                print(f"Failed to parse JSON from response: {json_match.group()}")
                # Fallback to parsing manually
                features = parse_manual_features(response_text)
        else:
            # Parse manually if no JSON found
            features = parse_manual_features(response_text)

        return jsonify({
            'success': True,
            'features': features
        })

    except Exception as e:
        print(f"Image analysis error: {e}")
        import traceback
        traceback.print_exc()  # Print full traceback for debugging
        # Fallback to simulated data on any error
        simulated_features = {
            "material": "premium material",
            "type": "product",
            "features": "standard features",
            "color": "various",
            "style": "modern",
            "condition": "new"
        }
        return jsonify({
            'success': True,
            'features': simulated_features
        })


def original_parse_manual_features(text):
    """Original parse_manual_features function - BACKUP VERSION"""
    # Simple keyword extraction as fallback
    features = {
        "material": "unknown material",
        "type": "unknown product",
        "features": "various features",
        "color": "unknown color",
        "style": "unknown style",
        "condition": "unknown condition"
    }

    text_lower = text.lower()

    # Material extraction
    materials = ["leather", "cotton", "plastic", "metal", "fabric", "wood", "rubber", "silicone", "glass"]
    for material in materials:
        if material in text_lower:
            features["material"] = material
            break

    # Type extraction
    types = ["wallet", "phone", "case", "dress", "shirt", "shoes", "bag", "electronics"]
    for ptype in types:
        if ptype in text_lower:
            features["type"] = ptype + ("" if not ptype.endswith("s") else "s")
            break

    # Color extraction
    colors = ["black", "white", "brown", "blue", "red", "green", "yellow", "pink", "gray"]
    for color in colors:
        if color in text_lower:
            features["color"] = color
            break

    return features
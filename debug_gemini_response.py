#!/usr/bin/env python3
"""
Debug script to test Gemini response parsing
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from delivery_detection_service import get_delivery_detection_service
import json

def debug_gemini_response():
    """Debug what Gemini actually returns"""
    print("=== Debugging Gemini Response ===")

    service = get_delivery_detection_service()

    # Test with a simple delivery message
    test_message = "Where is my order?"

    print(f"Testing message: '{test_message}'")
    print(f"Template:\n{service.template}\n")

    # Generate the actual prompt
    prompt = service.template.format(message=test_message)
    print(f"Generated prompt:\n{prompt}\n")

    # Get the raw LLM response
    llm = service.llm
    raw_response = llm.generate_text(
        prompt,
        temperature=0.1,
        max_tokens=200
    )

    print(f"Raw Gemini response:\n{repr(raw_response)}\n")
    print(f"Raw response (formatted):\n{raw_response}\n")

    if raw_response:
        # Try to parse it
        try:
            # Try the same parsing logic as in the service
            cleaned_response = raw_response.strip()

            # Remove common JSON response issues
            lines = cleaned_response.split('\n')
            json_lines = []
            in_json = False

            for line in lines:
                line = line.strip()
                if line.startswith('```json'):
                    in_json = True
                    continue
                elif line.startswith('```'):
                    in_json = False
                    continue
                elif in_json or line.startswith('{') or line.startswith('"'):
                    json_lines.append(line)

            if json_lines:
                cleaned_response = ' '.join(json_lines)

            # Remove code block markers if they exist
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:]
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response[:-3]
            cleaned_response = cleaned_response.strip()

            # Try to find JSON object in the response
            start_idx = cleaned_response.find('{')
            end_idx = cleaned_response.rfind('}')

            if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                json_str = cleaned_response[start_idx:end_idx + 1]
                result = json.loads(json_str)
            else:
                result = json.loads(cleaned_response)

            print("✅ Parsed successfully!")
            print(f"Parsed result: {result}")

        except json.JSONDecodeError as e:
            print(f"❌ JSON parsing failed: {e}")
            print(f"Cleaned response: {repr(cleaned_response)}")

            # Try to find what might be the JSON part
            if '{' in cleaned_response and '}' in cleaned_response:
                start = cleaned_response.find('{')
                end = cleaned_response.rfind('}') + 1
                potential_json = cleaned_response[start:end]
                print(f"Potential JSON part: {repr(potential_json)}")

                try:
                    test_parse = json.loads(potential_json)
                    print(f"✅ Potential JSON parses successfully: {test_parse}")
                except:
                    print(f"❌ Potential JSON also fails to parse")

if __name__ == "__main__":
    debug_gemini_response()
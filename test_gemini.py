#!/usr/bin/env python3
"""
Test script for Gemini LLM connection
"""

import os
import sys
from dotenv import load_dotenv
from llm_module import test_llm_connection, get_llm_instance

# Load environment variables
load_dotenv()

def main():
    """Main test function"""
    print("🧪 Testing OpenRouter LLM Connection...")
    print("=" * 50)

    # Check if API key is set
    api_key = os.getenv('LLM_API_KEY')
    if not api_key or api_key == 'your-llm-api-key-here':
        print("❌ Error: LLM_API_KEY is not set in .env file")
        print("Please set your actual LLM API key in the .env file")
        sys.exit(1)

    print(f"✅ API Key is configured: {'*' * 10}{api_key[-10:] if len(api_key) > 10 else '***'}")

    # Test connection
    try:
        llm = get_llm_instance()

        # Show model info
        info = llm.get_model_info()
        print(f"📋 Model Info:")
        print(f"   - Model: {info['model_name']}")
        print(f"   - Temperature: {info['temperature']}")
        print(f"   - Max Tokens: {info['max_tokens']}")
        print()

        # Test basic connection
        print("🔗 Testing basic connection...")
        if llm.test_connection():
            print("✅ Basic connection test passed!")
        else:
            print("❌ Basic connection test failed!")
            sys.exit(1)

        # Test text generation
        print("\n💬 Testing text generation...")
        test_prompt = "What is Python? Give me a short answer."
        response = llm.generate_text(test_prompt)

        if response:
            print(f"✅ Text generation successful!")
            print(f"   Prompt: {test_prompt}")
            print(f"   Response: {response[:200]}...")
        else:
            print("❌ Text generation failed!")
            sys.exit(1)

        # Test chat functionality
        print("\n🗣️  Testing chat functionality...")
        chat_message = "Hello, can you help me understand AI?"
        chat_response = llm.chat(chat_message)

        if chat_response:
            print(f"✅ Chat functionality successful!")
            print(f"   Message: {chat_message}")
            print(f"   Response: {chat_response[:200]}...")
        else:
            print("❌ Chat functionality failed!")
            sys.exit(1)

        print("\n🎉 All tests passed! Gemini LLM is working correctly.")

    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
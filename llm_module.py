"""
LLM Module for connecting to LLM APIs (OpenRouter/Gemini)
"""

import os
import requests
import json
from typing import Optional, Dict, Any
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OpenRouterLLM:
    """OpenRouter LLM client for accessing various models including Gemini"""

    def __init__(self):
        """Initialize the OpenRouter LLM client"""
        load_dotenv()

        # Read configuration directly from .env file
        self.api_key = os.getenv('LLM_API_KEY', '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')
        self.base_url = os.getenv('LLM_BASE_URL', 'https://openrouter.ai/api')
        self.model_name = os.getenv('LLM_MODEL', 'google/gemini-2.5-flash')
        self.temperature = 0.7  # Fixed default temperature
        self.max_tokens = 2048  # Fixed default max tokens

        if not self.api_key:
            raise ValueError("LLM_API_KEY is not configured in .env file")

        # Set up headers for API requests
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000",  # Your app's URL
            "X-Title": "AI Ecommerce App",  # Your app's name
        }

        logger.info(f"OpenRouter LLM initialized with model: {self.model_name}")

    def test_connection(self) -> bool:
        """
        Test the connection to OpenRouter API

        Returns:
            bool: True if connection is successful, False otherwise
        """
        try:
            # Send a simple test message
            response = self.generate_text("Hello, this is a test message. Just say 'Connection successful!' in response.")

            if response:
                logger.info("✅ OpenRouter API connection test successful!")
                logger.info(f"Test response: {response[:100]}...")
                return True
            else:
                logger.error("❌ OpenRouter API connection test failed: No response received")
                return False

        except Exception as e:
            logger.error(f"❌ OpenRouter API connection test failed: {str(e)}")
            return False

    def generate_text(self, prompt: str, **kwargs) -> Optional[str]:
        """
        Generate text using OpenRouter API

        Args:
            prompt (str): The input prompt
            **kwargs: Additional generation parameters

        Returns:
            Optional[str]: Generated text or None if generation fails
        """
        try:
            # Prepare the request payload
            payload = {
                "model": self.model_name,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": kwargs.get('temperature', self.temperature),
                "max_tokens": kwargs.get('max_tokens', self.max_tokens),
            }

            # Make the API request
            response = requests.post(
                f"{self.base_url}/v1/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                if 'choices' in data and len(data['choices']) > 0:
                    content = data['choices'][0]['message']['content']
                    return content
                else:
                    logger.error("No choices in response from OpenRouter")
                    return None
            else:
                logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"Error generating text with OpenRouter: {str(e)}")
            return None

    def analyze_image(self, image_data: str, prompt: str, **kwargs) -> Optional[str]:
        """
        Analyze image using OpenRouter API with multimodal model

        Args:
            image_data (str): Base64 encoded image data
            prompt (str): The analysis prompt
            **kwargs: Additional generation parameters

        Returns:
            Optional[str]: Generated analysis or None if generation fails
        """
        try:
            # Prepare the content with both text and image
            content = [
                {
                    "type": "text",
                    "text": prompt
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": image_data
                    }
                }
            ]

            # Prepare the request payload
            payload = {
                "model": self.model_name,
                "messages": [
                    {
                        "role": "user",
                        "content": content
                    }
                ],
                "temperature": kwargs.get('temperature', self.temperature),
                "max_tokens": kwargs.get('max_tokens', self.max_tokens),
            }

            # Make the API request
            response = requests.post(
                f"{self.base_url}/v1/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=45  # Longer timeout for image analysis
            )

            if response.status_code == 200:
                data = response.json()
                if 'choices' in data and len(data['choices']) > 0:
                    content = data['choices'][0]['message']['content']
                    return content
                else:
                    logger.error("No choices in image analysis response from OpenRouter")
                    return None
            else:
                logger.error(f"OpenRouter API image analysis error: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"Error analyzing image with OpenRouter: {str(e)}")
            return None

    def chat(self, message: str, chat_history: Optional[list] = None) -> Optional[str]:
        """
        Chat with OpenRouter (maintains conversation context)

        Args:
            message (str): The user message
            chat_history (Optional[list]): Previous conversation history

        Returns:
            Optional[str]: Generated response or None if generation fails
        """
        try:
            # Prepare messages array
            messages = chat_history or []
            messages.append({
                "role": "user",
                "content": message
            })

            # Prepare the request payload
            payload = {
                "model": self.model_name,
                "messages": messages,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            }

            # Make the API request
            response = requests.post(
                f"{self.base_url}/v1/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()
                if 'choices' in data and len(data['choices']) > 0:
                    content = data['choices'][0]['message']['content']
                    return content
                else:
                    logger.error("No choices in response from OpenRouter")
                    return None
            else:
                logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            logger.error(f"Error in OpenRouter chat: {str(e)}")
            return None

    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the current model configuration

        Returns:
            Dict[str, Any]: Model information
        """
        return {
            'model_name': self.model_name,
            'base_url': self.base_url,
            'temperature': self.temperature,
            'max_tokens': self.max_tokens,
            'api_key_configured': bool(self.api_key)
        }


# Global instance
openrouter_llm = None

def get_llm_instance() -> OpenRouterLLM:
    """
    Get the global OpenRouter LLM instance

    Returns:
        OpenRouterLLM: The global LLM instance
    """
    global openrouter_llm
    if openrouter_llm is None:
        openrouter_llm = OpenRouterLLM()
    return openrouter_llm

def test_llm_connection() -> bool:
    """
    Test the connection to OpenRouter API using the global instance

    Returns:
        bool: True if connection is successful, False otherwise
    """
    try:
        llm = get_llm_instance()
        return llm.test_connection()
    except Exception as e:
        logger.error(f"Failed to test OpenRouter connection: {str(e)}")
        return False
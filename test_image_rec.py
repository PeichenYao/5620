from openai import OpenAI
import base64
import os

def load_image_as_base64(image_path):
    """Load image and convert to base64 format"""
    try:
        with open(image_path, "rb") as image_file:
            image_data = image_file.read()
            base64_string = base64.b64encode(image_data).decode('utf-8')
            return f"data:image/jpeg;base64,{base64_string}"
    except Exception as e:
        print(f"Error loading image: {e}")
        return None

client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key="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",
)

# Load the local phone image
image_path = "images/phone.png"
print(f"Loading image from {image_path}...")
image_data = load_image_as_base64(image_path)

if not image_data:
    print("Failed to load image")
    exit(1)

print(f"Image loaded successfully (length: {len(image_data)} characters)")

# 多模态示例：图片理解
print("Sending image to Claude for analysis...")
completion = client.chat.completions.create(
  model="anthropic/claude-sonnet-4",
  messages=[
    {
      "role": "user",
      "content": [
        {
          "type": "text",
          "text": "Please describe what you see in this image in detail. What type of device is this? What are its features and characteristics? What can you tell about its design and condition?"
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
  max_tokens=500,
  temperature=0.7
)

print("\n=== Image Analysis Result ===")
print(completion.choices[0].message.content)
print("\n=== Token Usage ===")
if completion.usage:
    print(f"Input tokens: {completion.usage.prompt_tokens}")
    print(f"Output tokens: {completion.usage.completion_tokens}")
    print(f"Total tokens: {completion.usage.total_tokens}")

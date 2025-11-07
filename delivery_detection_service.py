"""
Delivery Detection Service for identifying delivery-related messages
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from llm_module import get_llm_instance

logger = logging.getLogger(__name__)

class DeliveryDetectionService:
    """Service for detecting delivery-related messages using AI"""

    def __init__(self):
        """Initialize the delivery detection service"""
        self.llm = get_llm_instance()
        self.template = self._load_delivery_detection_template()

    def _load_delivery_detection_template(self) -> str:
        """Load the delivery detection template"""
        try:
            with open('templates/gemini/delivery_detection.template', 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error loading delivery detection template: {e}")
            return self._get_fallback_template()

    def _get_fallback_template(self) -> str:
        """Fallback template if file loading fails"""
        return '''Analyze if this message is about delivery/shipping: "{message}"
Respond with JSON: {{"is_delivery_issue": true/false, "confidence": 0.0-1.0, "reasoning": "explanation"}}'''

    def is_first_message_within_5_minutes(self, sender_id: int, receiver_id: int, exclude_message_id: int = None) -> bool:
        """
        Check if this is the first message from sender to receiver within 5 minutes

        Args:
            sender_id (int): ID of the message sender
            receiver_id (int): ID of the message receiver
            exclude_message_id (int): ID of the current message to exclude from count

        Returns:
            bool: True if this is the first message within 5 minutes
        """
        try:
            # Use database manager for consistent connections
            from db_manager import get_db_manager
            db = get_db_manager()

            # Check for any messages from this sender to this receiver in the last 5 minutes
            five_minutes_ago = datetime.utcnow() - timedelta(minutes=5)

            print(f"🔍 DEBUG: Checking first message for {sender_id}->{receiver_id}")
            print(f"   Current time: {datetime.utcnow()}")
            print(f"   5 minutes ago: {five_minutes_ago}")

            # Build query with optional exclusion
            if exclude_message_id:
                query = """
                    SELECT COUNT(*) FROM chat_messages
                    WHERE sender_id = ? AND receiver_id = ?
                    AND created_at >= ?
                    AND id != ?
                """
                params = (sender_id, receiver_id, five_minutes_ago, exclude_message_id)
            else:
                query = """
                    SELECT COUNT(*) FROM chat_messages
                    WHERE sender_id = ? AND receiver_id = ?
                    AND created_at >= ?
                """
                params = (sender_id, receiver_id, five_minutes_ago)

            message_count = db.execute_query(query, params, fetch='one', commit=False)[0]

            print(f"   Message count in last 5 min: {message_count}")
            result = message_count == 0  # First message if count is 0
            print(f"   Is first message: {result}")

            return result

        except Exception as e:
            logger.error(f"Error checking first message status: {e}")
            print(f"❌ DEBUG: Error checking first message: {e}")
            import traceback
            traceback.print_exc()
            return False  # Default to False on error

    def detect_delivery_issue(self, message_text: str) -> Dict[str, Any]:
        """
        Detect if a message is about delivery issues using AI

        Args:
            message_text (str): The message text to analyze

        Returns:
            Dict[str, Any]: Detection result with is_delivery_issue, confidence, and reasoning
        """
        try:
            # Prepare the prompt
            prompt = self.template.format(message=message_text)

            # Get AI response
            response = self.llm.generate_text(
                prompt,
                temperature=0.1,  # Low temperature for consistent classification
                max_tokens=200
            )

            if response:
                # Try to parse the JSON response
                try:
                    # Clean up the response - remove any markdown code blocks and extra content
                    cleaned_response = response.strip()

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
                        cleaned_response = cleaned_response[7:]  # Remove ```json
                    if cleaned_response.endswith('```'):
                        cleaned_response = cleaned_response[:-3]  # Remove ```
                    cleaned_response = cleaned_response.strip()

                    # Try to find JSON object in the response
                    start_idx = cleaned_response.find('{')
                    end_idx = cleaned_response.rfind('}')

                    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                        json_str = cleaned_response[start_idx:end_idx + 1]
                        result = json.loads(json_str)
                    else:
                        result = json.loads(cleaned_response)

                    # Validate the response structure
                    if 'is_delivery_issue' in result and 'confidence' in result and 'reasoning' in result:
                        logger.info(f"Delivery detection result: {result}")
                        return result
                    else:
                        logger.warning("Invalid AI response structure, using fallback")
                        return self._fallback_detection(message_text)

                except json.JSONDecodeError as e:
                    logger.error(f"Error parsing AI response as JSON: {e}")
                    logger.error(f"Raw AI response: {response}")
                    return self._fallback_detection(message_text)
            else:
                logger.error("No response from AI for delivery detection")
                return self._fallback_detection(message_text)

        except Exception as e:
            logger.error(f"Error in delivery detection: {e}")
            return self._fallback_detection(message_text)

    def _fallback_detection(self, message_text: str) -> Dict[str, Any]:
        """
        Fallback detection using keyword matching when AI fails

        Args:
            message_text (str): The message text to analyze

        Returns:
            Dict[str, Any]: Detection result
        """
        delivery_keywords = [
            'delivery', 'deliver', 'ship', 'shipping', 'shipped', 'track', 'tracking',
            'package', 'order', 'arrive', 'arrival', 'receive', 'received', 'transit',
            'estimated', 'when will', 'where is', 'has my', 'status', 'location',
            'timeframe', 'how long', 'delivery date', 'shipping status'
        ]

        message_lower = message_text.lower()
        keyword_matches = sum(1 for keyword in delivery_keywords if keyword in message_lower)

        # Simple heuristic based on keyword matches
        is_delivery = keyword_matches >= 1
        confidence = min(0.3 + (keyword_matches * 0.2), 0.9) if is_delivery else 0.1

        reasoning = f"Keyword matching found {keyword_matches} delivery-related terms" if is_delivery else "No delivery-related keywords found"

        return {
            'is_delivery_issue': is_delivery,
            'confidence': confidence,
            'reasoning': reasoning,
            'method': 'fallback_keyword_matching'
        }

    def should_analyze_for_delivery(self, sender_id: int, receiver_id: int, message_text: str,
                                  is_first_message_after_page_load: bool = False,
                                  exclude_message_id: int = None) -> Dict[str, Any]:
        """
        Determine if a message should be analyzed for delivery detection
        and perform the analysis if criteria are met

        Args:
            sender_id (int): ID of the message sender
            receiver_id (int): ID of the message receiver
            message_text (str): The message text
            is_first_message_after_page_load (bool): Whether this is the first message after page load
            exclude_message_id (int): ID of the current message to exclude from count (deprecated)

        Returns:
            Dict[str, Any]: Analysis result with delivery detection info
        """
        # Use page load state instead of time window
        should_analyze = is_first_message_after_page_load

        result = {
            'should_analyze': should_analyze,
            'is_first_message_after_page_load': is_first_message_after_page_load,
            'delivery_analysis': None
        }

        if should_analyze:
            # Perform delivery detection
            delivery_result = self.detect_delivery_issue(message_text)
            result['delivery_analysis'] = delivery_result
            logger.info(f"First message after page load detected, analyzed for delivery: {delivery_result}")
        else:
            logger.info("Not the first message after page load, skipping delivery analysis")

        return result

# Global instance
delivery_detection_service = None

def get_delivery_detection_service() -> DeliveryDetectionService:
    """
    Get the global delivery detection service instance

    Returns:
        DeliveryDetectionService: The global service instance
    """
    global delivery_detection_service
    if delivery_detection_service is None:
        delivery_detection_service = DeliveryDetectionService()
    return delivery_detection_service
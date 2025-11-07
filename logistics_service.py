"""
Logistics Service for handling delivery tracking and customer service automation
"""

import sqlite3
import json
import logging
import pytz
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from llm_module import get_llm_instance

# Sydney timezone configuration
SYDNEY_TZ = pytz.timezone('Australia/Sydney')

def get_sydney_datetime():
    """Get timezone-aware datetime in Sydney timezone"""
    return datetime.now(SYDNEY_TZ)

logger = logging.getLogger(__name__)

class LogisticsService:
    """Service for handling logistics tracking and automated responses"""

    def __init__(self):
        """Initialize the logistics service"""
        self.llm = get_llm_instance()
        self.logistics_response_template = self._load_logistics_response_template()
        self.emotion_analysis_template = self._load_emotion_analysis_template()

    def _load_logistics_response_template(self) -> str:
        """Load the logistics response template"""
        try:
            with open('templates/gemini/logistics_response.template', 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error loading logistics response template: {e}")
            return self._get_fallback_logistics_template()

    def _load_emotion_analysis_template(self) -> str:
        """Load the emotion analysis template"""
        try:
            with open('templates/gemini/emotion_analysis.template', 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error loading emotion analysis template: {e}")
            return self._get_fallback_emotion_template()

    def _get_fallback_logistics_template(self) -> str:
        """Fallback template for logistics response"""
        return '''Customer inquiry: "{inquiry}"
Logistics information: {logistics_data}
Generate a polite, helpful response about delivery status.'''

    def _get_fallback_emotion_template(self) -> str:
        """Fallback template for emotion analysis"""
        return '''Analyze customer emotion: "{message}"
Respond with JSON: {{"is_urgent": true/false, "emotion": "emotion_type", "requires_human_agent": true/false}}'''

    def get_customer_logistics(self, customer_id: int, merchant_id: int) -> List[Dict[str, Any]]:
        """
        Get all undelivered orders for a customer from a specific merchant

        Args:
            customer_id (int): ID of the customer
            merchant_id (int): ID of the merchant

        Returns:
            List[Dict[str, Any]]: List of logistics information
        """
        try:
            conn = sqlite3.connect('ecommerce.db')
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            print(f"🔍 DEBUG: Getting logistics for customer {customer_id}, merchant {merchant_id}")

            cursor.execute("""
                SELECT lt.*, p.name as product_name, p.image_url as product_image
                FROM logistics_tracking lt
                JOIN products p ON lt.product_id = p.id
                WHERE lt.customer_id = ? AND lt.merchant_id = ? AND lt.is_delivered = FALSE
                ORDER BY lt.estimated_delivery ASC
            """, (customer_id, merchant_id))

            logistics_data = []
            for row in cursor.fetchall():
                logistics_info = dict(row)
                # Format dates for better readability
                if logistics_info['estimated_delivery']:
                    try:
                        if isinstance(logistics_info['estimated_delivery'], str):
                            logistics_info['estimated_delivery'] = datetime.fromisoformat(logistics_info['estimated_delivery'])
                        # Format to readable date
                        logistics_info['estimated_delivery_formatted'] = logistics_info['estimated_delivery'].strftime('%B %d, %Y at %I:%M %p')
                    except:
                        logistics_info['estimated_delivery_formatted'] = str(logistics_info['estimated_delivery'])
                logistics_data.append(logistics_info)

            conn.close()
            print(f"✅ DEBUG: Found {len(logistics_data)} undelivered orders for customer {customer_id} from merchant {merchant_id}")
            for i, item in enumerate(logistics_data):
                print(f"   Order {i+1}: {item['order_id']} - {item['product_name']} - {item['status']}")

            logger.info(f"Found {len(logistics_data)} undelivered orders for customer {customer_id} from merchant {merchant_id}")
            return logistics_data

        except Exception as e:
            logger.error(f"Error getting customer logistics: {e}")
            return []

    def generate_logistics_response(self, customer_inquiry: str, logistics_data: List[Dict[str, Any]]) -> Optional[str]:
        """
        Generate a polite response about logistics status using AI

        Args:
            customer_inquiry (str): The customer's original message
            logistics_data (List[Dict[str, Any]]): Logistics information

        Returns:
            Optional[str]: Generated response
        """
        try:
            if not logistics_data:
                return "I don't see any active orders in transit. Your order may have been delivered or not yet shipped. Please contact our support team for more details."

            # Format logistics data for the prompt
            logistics_info = []
            for item in logistics_data:
                info = {
                    'order_id': item['order_id'],
                    'product_name': item['product_name'],
                    'status': item['status'],
                    'tracking_number': item['tracking_number'],
                    'carrier': item['carrier'],
                    'estimated_delivery': item.get('estimated_delivery_formatted', 'Unknown'),
                    'current_location': item.get('current_location', 'Unknown')
                }
                logistics_info.append(info)

            # Prepare the prompt
            prompt = self.logistics_response_template.format(
                inquiry=customer_inquiry,
                logistics_data=json.dumps(logistics_info, indent=2)
            )

            # Get AI response
            response = self.llm.generate_text(
                prompt,
                temperature=0.3,  # Lower temperature for consistent responses
                max_tokens=300
            )

            if response:
                logger.info(f"Generated logistics response: {response[:100]}...")
                return response.strip()
            else:
                logger.error("No response from AI for logistics")
                return self._generate_fallback_logistics_response(logistics_data)

        except Exception as e:
            logger.error(f"Error generating logistics response: {e}")
            return self._generate_fallback_logistics_response(logistics_data)

    def _generate_fallback_logistics_response(self, logistics_data: List[Dict[str, Any]]) -> str:
        """Generate a fallback response when AI fails"""
        if not logistics_data:
            return "I don't see any active orders in transit."

        responses = []
        for item in logistics_data:
            order_id = item['order_id']
            status = item['status']
            estimated = item.get('estimated_delivery_formatted', 'Unknown')

            if status == 'Out for Delivery':
                responses.append(f"Order {order_id} is out for delivery today!")
            elif status == 'In Transit':
                responses.append(f"Order {order_id} is in transit, expected by {estimated}.")
            elif status == 'Shipped':
                responses.append(f"Order {order_id} has been shipped and will arrive by {estimated}.")
            else:
                responses.append(f"Order {order_id} is currently {status.lower()}.")

        return " ".join(responses)

    def analyze_customer_emotion(self, message: str) -> Dict[str, Any]:
        """
        Analyze customer emotion and urgency using AI

        Args:
            message (str): Customer's message

        Returns:
            Dict[str, Any]: Analysis result
        """
        try:
            # Prepare the prompt
            prompt = self.emotion_analysis_template.format(message=message)

            # Get AI response
            response = self.llm.generate_text(
                prompt,
                temperature=0.1,  # Very low temperature for consistent classification
                max_tokens=200
            )

            if response:
                # Try to parse JSON response
                try:
                    # Clean up the response
                    cleaned_response = response.strip()
                    if cleaned_response.startswith('```json'):
                        cleaned_response = cleaned_response[7:]
                    if cleaned_response.endswith('```'):
                        cleaned_response = cleaned_response[:-3]
                    cleaned_response = cleaned_response.strip()

                    # Find JSON object
                    start_idx = cleaned_response.find('{')
                    end_idx = cleaned_response.rfind('}')
                    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                        json_str = cleaned_response[start_idx:end_idx + 1]
                        result = json.loads(json_str)
                    else:
                        result = json.loads(cleaned_response)

                    # Validate structure
                    if 'is_urgent' in result and 'emotion' in result and 'requires_human_agent' in result:
                        logger.info(f"Emotion analysis result: {result}")
                        return result
                    else:
                        logger.warning("Invalid emotion analysis structure, using fallback")
                        return self._fallback_emotion_analysis(message)

                except json.JSONDecodeError as e:
                    logger.error(f"Error parsing emotion analysis response: {e}")
                    return self._fallback_emotion_analysis(message)
            else:
                logger.error("No response from AI for emotion analysis")
                return self._fallback_emotion_analysis(message)

        except Exception as e:
            logger.error(f"Error in emotion analysis: {e}")
            return self._fallback_emotion_analysis(message)

    def _fallback_emotion_analysis(self, message: str) -> Dict[str, Any]:
        """Fallback emotion analysis using keyword matching"""
        urgent_keywords = [
            'supposed to', 'should have', 'late', 'delayed', 'urgent', 'asap', 'immediately',
            'frustrated', 'angry', 'disappointed', 'terrible', 'awful', 'unacceptable',
            'waiting for days', 'weeks ago', 'months ago', 'where is my order', 'still waiting'
        ]

        message_lower = message.lower()
        urgent_count = sum(1 for keyword in urgent_keywords if keyword in message_lower)

        # Simple heuristic
        is_urgent = urgent_count >= 1
        requires_human = urgent_count >= 2 or 'frustrated' in message_lower or 'angry' in message_lower

        emotion = 'neutral'
        if 'angry' in message_lower or 'frustrated' in message_lower:
            emotion = 'angry'
        elif is_urgent:
            emotion = 'concerned'
        elif any(word in message_lower for word in ['please', 'thank', 'appreciate']):
            emotion = 'polite'

        return {
            'is_urgent': is_urgent,
            'emotion': emotion,
            'requires_human_agent': requires_human,
            'method': 'fallback_keyword_matching'
        }

    def create_customer_service_ticket(self, conversation_id: int, customer_id: int, merchant_id: int,
                                    ticket_type: str, requires_human: bool = False, priority: int = 1) -> int:
        """
        Create a customer service ticket

        Args:
            conversation_id (int): ID of the conversation
            customer_id (int): ID of the customer
            merchant_id (int): ID of the merchant
            ticket_type (str): Type of ticket
            requires_human (bool): Whether human agent is required
            priority (int): Priority level (1-3)

        Returns:
            int: Ticket ID
        """
        try:
            # Use database manager to avoid locking issues
            from db_manager import get_db_manager
            db = get_db_manager()

            ticket_id = db.execute_query("""
                INSERT INTO customer_service_tickets
                (conversation_id, customer_id, merchant_id, ticket_type, status,
                 priority, requires_human_agent, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'open', ?, ?, ?, ?)
            """, (conversation_id, customer_id, merchant_id, ticket_type,
                  priority, requires_human, get_sydney_datetime(), get_sydney_datetime()), commit=True)

            logger.info(f"Created customer service ticket {ticket_id} for conversation {conversation_id}")
            return ticket_id

        except Exception as e:
            logger.error(f"Error creating customer service ticket: {e}")
            import traceback
            traceback.print_exc()
            return None

    def send_automated_reply(self, sender_id: int, receiver_id: int, message_text: str,
                           conversation_id: int = None, product_id: int = None) -> bool:
        """
        Send an automated reply in the chat using database manager

        Args:
            sender_id (int): ID of the sender (system/merchant)
            receiver_id (int): ID of the receiver (customer)
            message_text (str): Message content
            conversation_id (int): ID of the conversation
            product_id (int): ID of the product

        Returns:
            bool: True if successful
        """
        try:
            print(f"🤖 DEBUG: Sending automated reply from {sender_id} to {receiver_id}")
            print(f"   Message: {message_text[:100]}...")
            print(f"   Conversation: {conversation_id}, Product: {product_id}")

            # Use a fresh database connection to avoid locking issues
            import sqlite3
            from datetime import datetime

            conn = sqlite3.connect('ecommerce.db', timeout=30.0)
            conn.execute('PRAGMA journal_mode=WAL')
            cursor = conn.cursor()

            # Insert the automated reply
            cursor.execute("""
                INSERT INTO chat_messages
                (sender_id, receiver_id, product_id, message_text, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (sender_id, receiver_id, product_id, message_text.strip(),
                  get_sydney_datetime(), get_sydney_datetime()))

            reply_message_id = cursor.lastrowid

            # Update conversation with last message info if needed
            if conversation_id and reply_message_id:
                cursor.execute("""
                    UPDATE chat_conversations
                    SET last_message_id = ?, last_message_time = ?, updated_at = ?
                    WHERE id = ?
                """, (reply_message_id, get_sydney_datetime(), get_sydney_datetime(), conversation_id))

            # Commit all changes together
            conn.commit()
            conn.close()

            if reply_message_id:
                print(f"✅ DEBUG: Automated reply sent successfully! Message ID: {reply_message_id}")
                logger.info(f"Automated reply sent: {message_text[:50]}...")
                return True
            else:
                print(f"❌ DEBUG: Failed to insert automated reply")
                return False

        except Exception as e:
            print(f"❌ DEBUG: Error sending automated reply: {e}")
            logger.error(f"Error sending automated reply: {e}")
            import traceback
            traceback.print_exc()
            return False

# Global instance
logistics_service = None

def get_logistics_service() -> LogisticsService:
    """
    Get the global logistics service instance

    Returns:
        LogisticsService: The global service instance
    """
    global logistics_service
    if logistics_service is None:
        logistics_service = LogisticsService()
    return logistics_service
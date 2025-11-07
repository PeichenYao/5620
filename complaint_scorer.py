"""
Complaint Scorer Module for AI-powered complaint evaluation
"""

import json
import logging
from typing import Optional, Dict, Any
from llm_module import get_llm_instance

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ComplaintScorer:
    """AI-powered complaint scoring service using Gemini"""

    def __init__(self):
        """Initialize the complaint scorer"""
        self.llm = get_llm_instance()

    def score_complaint(self, complaint_id: str, complaint_text: str) -> Optional[Dict[str, Any]]:
        """
        Score a complaint using AI analysis

        Args:
            complaint_id (str): UUID of the complaint
            complaint_text (str): Text content of the complaint

        Returns:
            Optional[Dict[str, Any]]: Scoring result with uuid and score, or None if failed
        """
        try:
            # Create the scoring prompt
            prompt = self._create_scoring_prompt(complaint_text)

            # Generate scoring using Gemini
            response = self.llm.generate_text(
                prompt,
                temperature=0.3,  # Lower temperature for more consistent scoring
                max_tokens=500
            )

            if response:
                # Parse the response
                scoring_result = self._parse_scoring_response(response, complaint_id)

                if scoring_result:
                    logger.info(f"Successfully scored complaint {complaint_id}: {scoring_result}")
                    return scoring_result
                else:
                    logger.error(f"Failed to parse scoring response for complaint {complaint_id}")
                    return None
            else:
                logger.error(f"No response from LLM for complaint {complaint_id}")
                return None

        except Exception as e:
            logger.error(f"Error scoring complaint {complaint_id}: {str(e)}")
            return None

    def _create_scoring_prompt(self, complaint_text: str) -> str:
        """
        Create the prompt for complaint scoring

        Args:
            complaint_text (str): The complaint text to analyze

        Returns:
            str: The formatted prompt for the LLM
        """
        prompt = f"""
You are a customer service complaint analysis AI. Please analyze the following complaint and provide a score based on these criteria:

COMPLAINT TEXT:
"{complaint_text}"

SCORING CRITERIA:
1. Sentiment: (score 1-4)
   - Positive (1): Customer is satisfied or has minor suggestions
   - Neutral (2): Customer is stating facts without strong emotion
   - Negative (3): Customer is unhappy or frustrated
   - Very Negative (4): Customer is extremely angry, disappointed, or feels betrayed

2. Urgency: (score 1-4)
   - Low (1): Can be addressed in normal business hours
   - Medium (2): Should be addressed within 24 hours
   - High (3): Needs immediate attention (within few hours)
   - Critical (4): Requires immediate emergency response

3. Category: (score 1-4)
   - Delivery (1): Issues related to shipping, delivery time, packaging
   - Product Quality (2): Defects, malfunctions, product not as described
   - Service (3): Customer service, support, communication issues
   - Other (4): Billing, returns, policy, or miscellaneous issues

Please analyze the complaint and provide your response in this exact JSON format:
{{
    "uuid": "the_complaint_uuid_provided",
    "sentiment": "Positive/Neutral/Negative/Very Negative",
    "sentiment_score": 1-4,
    "urgency": "Low/Medium/High/Critical",
    "urgency_score": 1-4,
    "category": "Delivery/Product Quality/Service/Other",
    "category_score": 1-4,
    "total_score": sum_of_all_scores,
    "explanation": "brief explanation of your scoring decision"
}}

The complaint UUID is: [INSERT_UUID_HERE]

Please provide only the JSON response, no additional text.
"""
        return prompt

    def _parse_scoring_response(self, response: str, complaint_id: str) -> Optional[Dict[str, Any]]:
        """
        Parse the LLM response to extract scoring data

        Args:
            response (str): Raw response from LLM
            complaint_id (str): Original complaint UUID

        Returns:
            Optional[Dict[str, Any]]: Parsed scoring result or None if failed
        """
        try:
            # Try to extract JSON from the response
            response = response.strip()

            # Look for JSON content between { and }
            start_idx = response.find('{')
            end_idx = response.rfind('}')

            if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx + 1]

                # Parse the JSON
                scoring_data = json.loads(json_str)

                # Validate required fields
                required_fields = ['sentiment_score', 'urgency_score', 'category_score', 'total_score']
                for field in required_fields:
                    if field not in scoring_data:
                        logger.warning(f"Missing field {field} in scoring response")

                # Ensure the UUID matches
                scoring_data['uuid'] = complaint_id

                # Validate score ranges
                if (1 <= scoring_data.get('sentiment_score', 0) <= 4 and
                    1 <= scoring_data.get('urgency_score', 0) <= 4 and
                    1 <= scoring_data.get('category_score', 0) <= 4):

                    # Calculate total score if not provided or incorrect
                    expected_total = (scoring_data.get('sentiment_score', 0) +
                                    scoring_data.get('urgency_score', 0) +
                                    scoring_data.get('category_score', 0))

                    if scoring_data.get('total_score') != expected_total:
                        scoring_data['total_score'] = expected_total
                        logger.info(f"Corrected total score to {expected_total}")

                    return {
                        'uuid': scoring_data['uuid'],
                        'score': scoring_data['total_score'],
                        'sentiment': scoring_data.get('sentiment'),
                        'sentiment_score': scoring_data.get('sentiment_score'),
                        'urgency': scoring_data.get('urgency'),
                        'urgency_score': scoring_data.get('urgency_score'),
                        'category': scoring_data.get('category'),
                        'category_score': scoring_data.get('category_score'),
                        'explanation': scoring_data.get('explanation', 'No explanation provided')
                    }
                else:
                    logger.error(f"Invalid score ranges in response: {scoring_data}")
                    return None

            else:
                logger.error("No valid JSON found in response")
                return None

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            return None
        except Exception as e:
            logger.error(f"Error parsing scoring response: {e}")
            return None

    def test_scoring(self) -> bool:
        """
        Test the complaint scoring functionality

        Returns:
            bool: True if test is successful, False otherwise
        """
        try:
            test_complaint = "The product I received is completely broken and doesn't work at all. I need this urgently for my business and customer service was terrible!"
            test_uuid = "test-uuid-12345"

            result = self.score_complaint(test_uuid, test_complaint)

            if result and result.get('uuid') == test_uuid and result.get('score'):
                logger.info("✅ Complaint scoring test successful!")
                logger.info(f"Test result: Score={result.get('score')}, Sentiment={result.get('sentiment')}")
                return True
            else:
                logger.error("❌ Complaint scoring test failed")
                return False

        except Exception as e:
            logger.error(f"❌ Complaint scoring test failed: {str(e)}")
            return False


# Global instance
complaint_scorer = None

def get_complaint_scorer() -> ComplaintScorer:
    """
    Get the global complaint scorer instance

    Returns:
        ComplaintScorer: The global complaint scorer instance
    """
    global complaint_scorer
    if complaint_scorer is None:
        complaint_scorer = ComplaintScorer()
    return complaint_scorer

def test_complaint_scorer() -> bool:
    """
    Test the complaint scorer functionality

    Returns:
        bool: True if test is successful, False otherwise
    """
    try:
        scorer = get_complaint_scorer()
        return scorer.test_scoring()
    except Exception as e:
        logger.error(f"Failed to test complaint scorer: {str(e)}")
        return False
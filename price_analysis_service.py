import sqlite3
import json
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import requests
from llm_module import get_llm_instance


class PriceAnalysisService:
    """Service for analyzing product prices and generating recommendations"""

    def __init__(self):
        self.db_path = 'ecommerce.db'
        self.llm = get_llm_instance()

    def get_price_comparison_data(self) -> Dict[str, Dict[str, List[float]]]:
        """
        Get price comparison data for tracked products
        Returns format: {"product_name": {"our_prices": [...], "competitor_prices": [...]}}
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Get all tracked products
            cursor.execute("SELECT product_name FROM tracked_product WHERE is_active = 1")
            tracked_products = [row[0] for row in cursor.fetchall()]

            result = {}

            for product_name in tracked_products:
                # Get our prices for this product
                cursor.execute("""
                    SELECT DISTINCT price FROM products
                    WHERE name = ? AND is_active = 1
                """, (product_name,))
                our_prices = [float(row[0]) for row in cursor.fetchall()]

                # Get competitor prices for this product
                cursor.execute("""
                    SELECT DISTINCT price FROM competitor_product
                    WHERE product_name = ?
                """, (product_name,))
                competitor_prices = [float(row[0]) for row in cursor.fetchall()]

                result[product_name] = {
                    "our_prices": our_prices,
                    "competitor_prices": competitor_prices
                }

            conn.close()
            return result

        except Exception as e:
            print(f"Error getting price comparison data: {e}")
            return {}

    def analyze_prices_with_gemini(self, price_data: Dict[str, Dict[str, List[float]]]) -> Dict[str, float]:
        """
        Send price data to Gemini for analysis and get recommendations
        Returns format: {"product_name": percentage_change}
        """
        try:
            # Prepare the prompt for Gemini
            prompt = self._prepare_analysis_prompt(price_data)

            # Get analysis from Gemini
            response = self.llm.generate_text(prompt)

            # Parse the response
            recommendations = self._parse_gemini_response(response)

            return recommendations

        except Exception as e:
            print(f"Error analyzing prices with Gemini: {e}")
            return {}

    def _prepare_analysis_prompt(self, price_data: Dict[str, Dict[str, List[float]]]) -> str:
        """Prepare prompt for Gemini analysis"""
        prompt = """As a pricing expert, analyze the following product price data and provide recommendations.

For each product, I'll show you our current prices and competitor prices. Please analyze and recommend if we should increase or decrease our prices by what percentage.

Format your response as a JSON object like this:
{
    "Product Name": percentage_change,
    "Product Name 2": percentage_change
}

Where percentage_change is a positive number (increase) or negative number (decrease).

Here's the data:

"""

        for product_name, data in price_data.items():
            prompt += f"\n{product_name}:\n"
            prompt += f"  Our prices: {data['our_prices']}\n"
            prompt += f"  Competitor prices: {data['competitor_prices']}\n"

        prompt += """
\nAnalyze each product and determine if our pricing is reasonable compared to the market.
Consider factors like:
- Are we significantly above or below market average?
- What's a competitive price point?
- Any patterns in competitor pricing?

Return only the JSON response with recommended percentage changes.
"""

        return prompt

    def _parse_gemini_response(self, response: str) -> Dict[str, float]:
        """Parse Gemini response to extract percentage changes"""
        try:
            # Try to extract JSON from response
            if "```json" in response:
                json_start = response.find("```json") + 7
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
            else:
                # Look for JSON object in response
                start = response.find("{")
                end = response.rfind("}") + 1
                if start != -1 and end != -1:
                    json_str = response[start:end]
                else:
                    return {}

            recommendations = json.loads(json_str)

            # Convert to proper format (ensure float values)
            result = {}
            for product, change in recommendations.items():
                try:
                    result[str(product)] = float(change)
                except (ValueError, TypeError):
                    continue

            return result

        except Exception as e:
            print(f"Error parsing Gemini response: {e}")
            print(f"Response was: {response}")
            return {}

    def generate_price_alerts(self, recommendations: Dict[str, float]) -> List[Dict[str, Any]]:
        """Generate price alerts based on Gemini recommendations"""
        alerts = []

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            for product_name, percentage_change in recommendations.items():
                # Get our current price
                cursor.execute("""
                    SELECT price FROM products
                    WHERE name = ? AND is_active = 1
                    LIMIT 1
                """, (product_name,))
                result = cursor.fetchone()

                if not result:
                    continue

                current_price = float(result[0])
                recommended_price = current_price * (1 + percentage_change / 100)

                # Check if price difference exceeds 10% threshold
                if abs(percentage_change) >= 10:
                    # Determine alert type
                    if percentage_change > 0:
                        alert_type = "price_too_low"
                        message = f"{product_name} is priced {abs(percentage_change):.1f}% below market average"
                    else:
                        alert_type = "price_too_high"
                        message = f"{product_name} is priced {abs(percentage_change):.1f}% above market average"

                    alert = {
                        "product_name": product_name,
                        "current_price": current_price,
                        "recommended_price": round(recommended_price, 2),
                        "price_difference_percentage": round(percentage_change, 2),
                        "alert_type": alert_type,
                        "message": message,
                        "status": "pending"
                    }

                    alerts.append(alert)

                    # Save to database
                    cursor.execute("""
                        INSERT OR REPLACE INTO price_alerts
                        (product_name, current_price, recommended_price, price_difference_percentage,
                         alert_type, status, gemini_analysis, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        product_name, current_price, round(recommended_price, 2),
                        round(percentage_change, 2), alert_type, "pending",
                        json.dumps({"recommendation": percentage_change, "analysis": message}),
                        datetime.utcnow(), datetime.utcnow()
                    ))

            conn.commit()
            conn.close()

        except Exception as e:
            print(f"Error generating price alerts: {e}")

        return alerts

    def get_pending_alerts(self) -> List[Dict[str, Any]]:
        """Get all pending price alerts"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, product_name, current_price, recommended_price,
                       price_difference_percentage, alert_type, gemini_analysis, created_at
                FROM price_alerts
                WHERE status = 'pending'
                ORDER BY created_at DESC
            """)

            alerts = []
            for row in cursor.fetchall():
                alert = {
                    "id": row[0],
                    "product_name": row[1],
                    "current_price": float(row[2]),
                    "recommended_price": float(row[3]),
                    "price_difference_percentage": float(row[4]),
                    "alert_type": row[5],
                    "gemini_analysis": json.loads(row[6]) if row[6] else {},
                    "created_at": row[7]
                }
                alerts.append(alert)

            conn.close()
            return alerts

        except Exception as e:
            print(f"Error getting pending alerts: {e}")
            return []

    def approve_price_change(self, alert_id: int, approved_by: str) -> bool:
        """Approve a price change and update product prices"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Get alert details
            cursor.execute("""
                SELECT product_name, current_price, recommended_price
                FROM price_alerts
                WHERE id = ? AND status = 'pending'
            """, (alert_id,))

            alert = cursor.fetchone()
            if not alert:
                conn.close()
                return False

            product_name, current_price, recommended_price = alert

            # Update all products with this name
            cursor.execute("""
                UPDATE products
                SET price = ?, updated_at = ?
                WHERE name = ?
            """, (recommended_price, datetime.utcnow(), product_name))

            # Record in history
            change_percentage = ((recommended_price - current_price) / current_price) * 100
            cursor.execute("""
                INSERT INTO price_change_history
                (product_name, old_price, new_price, change_percentage,
                 reason, changed_by, approved_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                product_name, current_price, recommended_price,
                round(change_percentage, 2), "AI price optimization",
                "system", approved_by, datetime.utcnow()
            ))

            # Update alert status
            cursor.execute("""
                UPDATE price_alerts
                SET status = 'approved', updated_at = ?
                WHERE id = ?
            """, (datetime.utcnow(), alert_id))

            conn.commit()
            conn.close()

            print(f"Approved price change for {product_name}: ${current_price} -> ${recommended_price}")
            return True

        except Exception as e:
            print(f"Error approving price change: {e}")
            return False

    def run_price_analysis(self) -> Dict[str, Any]:
        """Run complete price analysis workflow"""
        try:
            print("Starting price analysis...")

            # Get price comparison data
            price_data = self.get_price_comparison_data()
            if not price_data:
                return {"success": False, "message": "No price data available"}

            # Get recommendations from Gemini
            recommendations = self.analyze_prices_with_gemini(price_data)
            if not recommendations:
                return {"success": False, "message": "Failed to get AI recommendations"}

            # Generate alerts
            alerts = self.generate_price_alerts(recommendations)

            result = {
                "success": True,
                "products_analyzed": len(price_data),
                "recommendations": len(recommendations),
                "alerts_generated": len(alerts),
                "alerts": alerts
            }

            print(f"Price analysis completed: {result}")
            return result

        except Exception as e:
            print(f"Error running price analysis: {e}")
            return {"success": False, "message": str(e)}


# Global instance
_price_analysis_service = None

def get_price_analysis_service():
    """Get or create price analysis service instance"""
    global _price_analysis_service
    if _price_analysis_service is None:
        _price_analysis_service = PriceAnalysisService()
    return _price_analysis_service


def start_price_analysis_scheduler():
    """Start background scheduler for price analysis (every 6 hours)"""
    def run_analysis():
        try:
            service = get_price_analysis_service()
            result = service.run_price_analysis()
            print(f"Scheduled price analysis result: {result}")
        except Exception as e:
            print(f"Error in scheduled price analysis: {e}")
        finally:
            # Schedule next run
            timer = threading.Timer(6 * 60 * 60, run_analysis)  # 6 hours
            timer.daemon = True
            timer.start()

    # Start first run
    timer = threading.Timer(60, run_analysis)  # Start after 1 minute
    timer.daemon = True
    timer.start()

    print("Price analysis scheduler started (runs every 6 hours)")
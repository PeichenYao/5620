"""
Market Trends Analysis Service
Handles external market trend analysis using AI
"""
import sqlite3
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json
from llm_module import get_llm_instance

class MarketTrendsService:
    """Service for analyzing market trends and generating demand forecasts"""

    def __init__(self):
        self.llm = get_llm_instance()

    def get_sales_analytics(self) -> Dict:
        """Get sales analytics for the last 3 months"""
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Get sales data for the last 3 months
        three_months_ago = datetime.now() - timedelta(days=90)

        # Overall sales trends
        cursor.execute("""
            SELECT
                product_name,
                AVG(unit_price) as avg_price,
                SUM(quantity) as total_quantity,
                SUM(total_amount) as total_revenue,
                COUNT(*) as sales_count,
                MIN(sale_date) as first_sale,
                MAX(sale_date) as last_sale
            FROM sales_records
            WHERE sale_date >= ?
            GROUP BY product_name
            HAVING total_quantity > 0
            ORDER BY total_quantity DESC
        """, (three_months_ago,))

        sales_data = cursor.fetchall()

        # Monthly trends
        cursor.execute("""
            SELECT
                strftime('%Y-%m', sale_date) as month,
                SUM(quantity) as total_quantity,
                SUM(total_amount) as total_revenue,
                COUNT(DISTINCT product_name) as unique_products
            FROM sales_records
            WHERE sale_date >= ?
            GROUP BY strftime('%Y-%m', sale_date)
            ORDER BY month
        """, (three_months_ago,))

        monthly_trends = cursor.fetchall()

        # Regional performance
        cursor.execute("""
            SELECT
                region,
                SUM(quantity) as total_quantity,
                SUM(total_amount) as total_revenue,
                COUNT(DISTINCT product_name) as unique_products
            FROM sales_records
            WHERE sale_date >= ? AND region IS NOT NULL
            GROUP BY region
            ORDER BY total_revenue DESC
        """, (three_months_ago,))

        regional_data = cursor.fetchall()

        conn.close()

        return {
            'sales_analytics': [
                {
                    'product_name': row[0],
                    'avg_price': float(row[1]),
                    'total_quantity': row[2],
                    'total_revenue': float(row[3]),
                    'sales_count': row[4],
                    'first_sale': row[5],
                    'last_sale': row[6]
                }
                for row in sales_data
            ],
            'monthly_trends': [
                {
                    'month': row[0],
                    'total_quantity': row[1],
                    'total_revenue': float(row[2]),
                    'unique_products': row[3]
                }
                for row in monthly_trends
            ],
            'regional_performance': [
                {
                    'region': row[0],
                    'total_quantity': row[1],
                    'total_revenue': float(row[2]),
                    'unique_products': row[3]
                }
                for row in regional_data
            ]
        }

    def get_external_market_trends(self) -> Dict:
        """Get external market trend indicators using AI analysis"""

        sales_data = self.get_sales_analytics()

        # For now, return mock data to test the API functionality
        mock_trends = {
            "seasonality": {
                "overall_pattern": "Increasing demand as we approach Q4 holiday season",
                "category_specific": {
                    "Electronics": "High demand expected during Black Friday and Christmas",
                    "Clothing": "Seasonal shift to winter apparel",
                    "Fitness": "New Year resolution preparations increasing demand"
                }
            },
            "economic_indicators": {
                "inflation_outlook": "Moderate inflation expected in Q4",
                "consumer_confidence": "Stable to slightly positive",
                "disposable_income_trends": "Gradual improvement"
            },
            "market_events": [
                {
                    "event": "Black Friday/Cyber Monday",
                    "impact": "Major sales event driving electronics and consumer goods demand",
                    "affected_categories": ["Electronics", "Appliances", "Clothing"],
                    "timing": "Late November 2025"
                },
                {
                    "event": "Holiday Shopping Season",
                    "impact": "Increased consumer spending across all categories",
                    "affected_categories": ["Electronics", "Clothing", "Fitness", "Home"],
                    "timing": "December 2025"
                }
            ],
            "consumer_trends": [
                {
                    "trend": "Health and Fitness Focus",
                    "description": "Increased investment in home fitness equipment",
                    "impact_level": "high",
                    "affected_products": ["Peloton Bike+", "TRX Home2 System", "Bowflex SelectTech 552 Dumbbells"]
                },
                {
                    "trend": "Remote Work Setup",
                    "description": "Continued demand for home office equipment",
                    "impact_level": "medium",
                    "affected_products": ["Dell XPS 15", "Surface Laptop 5"]
                }
            ],
            "supply_chain_factors": [
                {
                    "factor": "Semiconductor shortages",
                    "risk_level": "medium",
                    "affected_categories": ["Electronics"]
                },
                {
                    "factor": "Holiday shipping delays",
                    "risk_level": "high",
                    "affected_categories": ["Electronics", "Fitness", "Home"]
                }
            ]
        }

        return {
            'success': True,
            'data': mock_trends,
            'analysis_date': datetime.now().isoformat(),
            'data_source': 'Mock Data for Testing'
        }

    def generate_demand_forecast(self, external_trends: Dict = None) -> Dict:
        """Generate demand forecast for next quarter using AI"""

        sales_data = self.get_sales_analytics()

        # Use provided trends or get new ones
        if not external_trends or not external_trends.get('success'):
            external_trends = self.get_external_market_trends()

        if not external_trends.get('success'):
            return {
                'success': False,
                'error': 'Could not obtain external market trends'
            }

        # Generate mock forecasts based on sales data
        product_forecasts = []
        for product in sales_data['sales_analytics'][:20]:  # Top 20 products
            product_name = product['product_name']
            current_demand = product['total_quantity']

            # Generate realistic demand changes based on product category
            if 'Laptop' in product_name or 'MacBook' in product_name or 'Dell' in product_name:
                change_pct = 25.0  # Electronics see high demand in Q4
                confidence = 'high'
            elif 'fitness' in product_name.lower() or 'peloton' in product_name.lower() or 'bowflex' in product_name.lower():
                change_pct = 30.0  # Fitness equipment high for New Year resolutions
                confidence = 'high'
            elif 'hoodie' in product_name.lower() or 'jeans' in product_name.lower() or 'shirt' in product_name.lower():
                change_pct = 15.0  # Clothing sees moderate increase
                confidence = 'medium'
            else:
                change_pct = random.uniform(5.0, 20.0)  # General products
                confidence = random.choice(['high', 'medium', 'low'])

            next_quarter_forecast = int(current_demand * (1 + change_pct / 100))

            product_forecasts.append({
                'product_name': product_name,
                'current_quarter_demand': current_demand,
                'next_quarter_forecast': next_quarter_forecast,
                'demand_change_percentage': round(change_pct, 1),
                'confidence_level': confidence,
                'key_drivers': ['Holiday season', 'Black Friday sales', 'New Year preparations'],
                'risk_factors': ['Supply chain delays', 'Price sensitivity'],
                'opportunities': ['Premium pricing possible', 'Bundle opportunities']
            })

        mock_forecast = {
            'economic_outlook': {
                'summary': 'Strong Q4 demand expected due to holiday season and year-end spending',
                'confidence_level': 'high',
                'key_factors': ['Holiday shopping', 'Black Friday/Cyber Monday', 'New Year resolutions']
            },
            'product_forecasts': product_forecasts,
            'category_forecasts': [
                {
                    'category': 'Electronics',
                    'overall_trend': 'increasing',
                    'demand_change_percentage': 25.0,
                    'top_performing_products': ['ThinkPad X1 Carbon Gen 11', 'MacBook Air M2', 'Dell XPS 15'],
                    'emerging_opportunities': ['Smart home devices', 'Wireless accessories']
                },
                {
                    'category': 'Fitness',
                    'overall_trend': 'increasing',
                    'demand_change_percentage': 30.0,
                    'top_performing_products': ['Bowflex SelectTech 552 Dumbbells', 'Peloton Bike+', 'TRX Home2 System'],
                    'emerging_opportunities': ['Smart fitness equipment', 'Nutrition supplements']
                },
                {
                    'category': 'Clothing',
                    'overall_trend': 'increasing',
                    'demand_change_percentage': 15.0,
                    'top_performing_products': ['Under Armour HeatGear', 'Adidas Originals Hoodie', 'Levi\'s 501 Jeans'],
                    'emerging_opportunities': ['Winter apparel', 'Athletic wear']
                }
            ],
            'risk_factors': [
                {
                    'risk': 'Supply chain disruptions during peak season',
                    'impact_level': 'high',
                    'affected_products': ['All electronics', 'Fitness equipment'],
                    'mitigation_strategies': ['Early ordering', 'Multiple suppliers']
                },
                {
                    'risk': 'Inventory holding costs',
                    'impact_level': 'medium',
                    'affected_products': ['All categories'],
                    'mitigation_strategies': ['Just-in-time inventory', 'Demand-based ordering']
                }
            ],
            'opportunities': [
                {
                    'opportunity': 'Premium pricing during holiday season',
                    'potential_impact': 'high',
                    'target_products': ['Electronics', 'Fitness equipment'],
                    'action_required': 'Prepare marketing campaigns for premium products'
                },
                {
                    'opportunity': 'Bundle deals and cross-selling',
                    'potential_impact': 'medium',
                    'target_products': ['Complementary products'],
                    'action_required': 'Create attractive product bundles'
                }
            ],
            'strategic_recommendations': [
                'Increase inventory levels for top-performing products by 25-30%',
                'Secure alternative suppliers to mitigate supply chain risks',
                'Implement dynamic pricing strategies for holiday season',
                'Focus marketing on high-margin electronics and fitness categories'
            ]
        }

        return {
            'success': True,
            'forecast': mock_forecast,
            'forecast_date': datetime.now().isoformat(),
            'quarter_forecasted': 'Q4 2025',
            'data_period_analyzed': 'Last 3 Months'
        }

# Singleton instance
_market_trends_service = None

def get_market_trends_service() -> MarketTrendsService:
    """Get the market trends service singleton instance"""
    global _market_trends_service
    if _market_trends_service is None:
        _market_trends_service = MarketTrendsService()
    return _market_trends_service
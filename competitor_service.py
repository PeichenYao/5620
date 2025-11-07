import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Optional


class CompetitorService:
    """Service for managing competitor product data"""

    def __init__(self):
        self.db_path = 'ecommerce.db'

    def add_competitor_product(self, product_id: int, product_name: str,
                              competitor_name: str, price: float) -> bool:
        """Add a competitor product"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT OR REPLACE INTO competitor_product
                (product_id, product_name, competitor_name, price, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, (product_id, product_name, competitor_name, price, datetime.utcnow()))

            conn.commit()
            conn.close()
            return True

        except Exception as e:
            print(f"Error adding competitor product: {e}")
            return False

    def get_competitor_prices(self, product_name: str) -> List[Dict[str, Any]]:
        """Get all competitor prices for a product"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT competitor_name, price, updated_at
                FROM competitor_product
                WHERE product_name = ?
                ORDER BY price ASC
            """, (product_name,))

            results = []
            for row in cursor.fetchall():
                results.append({
                    "competitor_name": row[0],
                    "price": float(row[1]),
                    "updated_at": row[2]
                })

            conn.close()
            return results

        except Exception as e:
            print(f"Error getting competitor prices: {e}")
            return []

    def get_all_competitor_data(self) -> List[Dict[str, Any]]:
        """Get all competitor product data"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT cp.id, cp.product_id, cp.product_name, cp.competitor_name,
                       cp.price, cp.created_at, cp.updated_at
                FROM competitor_product cp
                ORDER BY cp.product_name, cp.price ASC
            """)

            results = []
            for row in cursor.fetchall():
                results.append({
                    "id": row[0],
                    "product_id": row[1],
                    "product_name": row[2],
                    "competitor_name": row[3],
                    "price": float(row[4]),
                    "created_at": row[5],
                    "updated_at": row[6]
                })

            conn.close()
            return results

        except Exception as e:
            print(f"Error getting all competitor data: {e}")
            return []

    def update_competitor_price(self, product_name: str, competitor_name: str,
                              new_price: float) -> bool:
        """Update competitor product price"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE competitor_product
                SET price = ?, updated_at = ?
                WHERE product_name = ? AND competitor_name = ?
            """, (new_price, datetime.utcnow(), product_name, competitor_name))

            conn.commit()
            conn.close()
            return True

        except Exception as e:
            print(f"Error updating competitor price: {e}")
            return False

    def delete_competitor_product(self, product_name: str, competitor_name: str) -> bool:
        """Delete a competitor product"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM competitor_product
                WHERE product_name = ? AND competitor_name = ?
            """, (product_name, competitor_name))

            conn.commit()
            conn.close()
            return True

        except Exception as e:
            print(f"Error deleting competitor product: {e}")
            return False

    def get_competitor_summary(self, product_name: str) -> Dict[str, Any]:
        """Get competitor price summary for a product"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    COUNT(*) as competitor_count,
                    MIN(price) as min_price,
                    MAX(price) as max_price,
                    AVG(price) as avg_price
                FROM competitor_product
                WHERE product_name = ?
            """, (product_name,))

            row = cursor.fetchone()
            if row and row[0] > 0:
                summary = {
                    "product_name": product_name,
                    "competitor_count": row[0],
                    "min_price": float(row[1]),
                    "max_price": float(row[2]),
                    "avg_price": float(row[3])
                }
            else:
                summary = {
                    "product_name": product_name,
                    "competitor_count": 0,
                    "min_price": 0,
                    "max_price": 0,
                    "avg_price": 0
                }

            conn.close()
            return summary

        except Exception as e:
            print(f"Error getting competitor summary: {e}")
            return {}

    def get_tracked_products_with_competitors(self) -> List[Dict[str, Any]]:
        """Get all tracked products with their competitor data"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT tp.product_name, tp.is_active
                FROM tracked_product tp
                WHERE tp.is_active = 1
                ORDER BY tp.product_name
            """)

            results = []
            for row in cursor.fetchall():
                product_name = row[0]

                # Get competitor prices for this product
                cursor.execute("""
                    SELECT competitor_name, price
                    FROM competitor_product
                    WHERE product_name = ?
                    ORDER BY price ASC
                """, (product_name,))

                competitors = []
                for comp_row in cursor.fetchall():
                    competitors.append({
                        "competitor_name": comp_row[0],
                        "price": float(comp_row[1])
                    })

                # Get our price
                cursor.execute("""
                    SELECT price
                    FROM products
                    WHERE name = ? AND is_active = 1
                    LIMIT 1
                """, (product_name,))

                our_price = None
                price_row = cursor.fetchone()
                if price_row:
                    our_price = float(price_row[0])

                results.append({
                    "product_name": product_name,
                    "our_price": our_price,
                    "competitors": competitors,
                    "is_active": bool(row[1])
                })

            conn.close()
            return results

        except Exception as e:
            print(f"Error getting tracked products with competitors: {e}")
            return []


# Global instance
_competitor_service = None

def get_competitor_service():
    """Get or create competitor service instance"""
    global _competitor_service
    if _competitor_service is None:
        _competitor_service = CompetitorService()
    return _competitor_service
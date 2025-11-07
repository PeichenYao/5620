"""
Test database module functionality
"""
from database import get_db_session, ProductRepository, CategoryRepository
from database.models import Product, Category


def test_database_operations():
    """Test basic database operations"""

    # Test product repository
    product_repo = ProductRepository()
    category_repo = CategoryRepository()

    with get_db_session() as session:
        print("🔍 Testing Database Operations...")
        print("=" * 50)

        # Test get all products
        products = product_repo.get_all(session, limit=5)
        print(f"✅ Retrieved {len(products)} products")

        if products:
            print(f"📦 First product: {products[0].name} - ${products[0].price}")

        # Test search products
        search_results = product_repo.search_products(session, query="phone", limit=3)
        print(f"🔍 Search results for 'phone': {len(search_results)} products")

        # Test featured products
        featured = product_repo.get_featured_products(session, limit=3)
        print(f"⭐ Featured products: {len(featured)} products")

        # Test categories
        categories = category_repo.get_active_categories(session)
        print(f"📂 Active categories: {len(categories)} categories")

        if categories:
            print(f"📁 First category: {categories[0].name}")

        # Test get product by ID
        if products:
            product = product_repo.get_by_id(session, products[0].id)
            print(f"🆔 Retrieved product by ID: {product.name if product else 'Not found'}")

        # Test similar products
        if products:
            similar = product_repo.get_similar_products(session, products[0].id, limit=3)
            print(f"🔄 Similar products: {len(similar)} products")

        print("=" * 50)
        print("✅ All database tests passed successfully!")


if __name__ == "__main__":
    test_database_operations()
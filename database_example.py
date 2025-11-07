"""
Database module usage examples
"""
from database import get_db_session, ProductRepository, CategoryRepository
from database.models import Product


def example_product_search():
    """Example: Search products with various filters"""
    product_repo = ProductRepository()

    with get_db_session() as session:
        print("🔍 Product Search Examples")
        print("=" * 40)

        # Search by keyword
        phones = product_repo.search_products(session, query="iPhone", limit=3)
        print(f"📱 Found {len(phones)} iPhones:")
        for phone in phones:
            print(f"  - {phone.name}: ${phone.price}")

        # Search by category
        laptops = product_repo.search_products(session, category="Laptops", limit=3)
        print(f"\n💻 Found {len(laptops)} laptops:")
        for laptop in laptops:
            print(f"  - {laptop.name}: ${laptop.price}")

        # Search by price range
        budget_products = product_repo.search_products(
            session,
            min_price=0,
            max_price=100,
            limit=3
        )
        print(f"\n💰 Budget products (under $100): {len(budget_products)} items")

        # Featured products
        featured = product_repo.get_featured_products(session, limit=5)
        print(f"\n⭐ Featured products:")
        for product in featured:
            print(f"  - {product.name}: ${product.price} (Rating: {product.rating})")


def example_category_operations():
    """Example: Category operations"""
    category_repo = CategoryRepository()

    with get_db_session() as session:
        print("\n📂 Category Operations")
        print("=" * 40)

        # Get all active categories
        categories = category_repo.get_active_categories(session)
        print(f"Total categories: {len(categories)}")

        # Display first 5 categories
        for i, category in enumerate(categories[:5]):
            print(f"  {i+1}. {category.name}")
            if category.description:
                print(f"     {category.description[:50]}...")

        # Get category by slug (example)
        # category = category_repo.get_by_slug(session, "electronics")
        # print(f"\nElectronics category: {category.name if category else 'Not found'}")


def example_product_details():
    """Example: Get detailed product information"""
    product_repo = ProductRepository()

    with get_db_session() as session:
        print("\n📦 Product Details Example")
        print("=" * 40)

        # Get first product
        products = product_repo.get_all(session, limit=1)
        if products:
            product = products[0]

            print(f"Product: {product.name}")
            print(f"ID: {product.id}")
            print(f"Price: ${product.price}")
            print(f"Category: {product.category}")
            print(f"Brand: {product.brand}")
            print(f"In Stock: {'Yes' if product.in_stock else 'No'}")
            print(f"Rating: {product.rating}/5 ({product.rating_count} reviews)")

            if product.description:
                print(f"Description: {product.description[:100]}...")

            # Get similar products
            similar = product_repo.get_similar_products(session, product.id, limit=3)
            print(f"\nSimilar products ({len(similar)}):")
            for sim_product in similar:
                print(f"  - {sim_product.name}: ${sim_product.price}")


def example_advanced_search():
    """Example: Advanced search with multiple filters"""
    product_repo = ProductRepository()

    with get_db_session() as session:
        print("\n🎯 Advanced Search Example")
        print("=" * 40)

        # Complex search: Apple products in Electronics category, price range $500-1500
        results = product_repo.search_products(
            session,
            query="Apple",
            category="Electronics",
            min_price=500,
            max_price=1500,
            in_stock=True,
            limit=5
        )

        print(f"Apple Electronics ($500-$1500, in stock): {len(results)} products")
        for product in results:
            print(f"  - {product.name}: ${product.price}")


if __name__ == "__main__":
    example_product_search()
    example_category_operations()
    example_product_details()
    example_advanced_search()

    print("\n✅ Database module examples completed successfully!")
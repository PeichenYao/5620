"""
Database operations for CRUD functionality
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, func

from .models import Product, Category, User, ProductReview


class BaseRepository:
    """Base repository with common CRUD operations"""

    def __init__(self, model_class):
        self.model_class = model_class

    def get_by_id(self, session: Session, id: int):
        """Get record by ID"""
        return session.query(self.model_class).filter(self.model_class.id == id).first()

    def get_all(self, session: Session, skip: int = 0, limit: int = 100):
        """Get all records with pagination"""
        return session.query(self.model_class).offset(skip).limit(limit).all()

    def create(self, session: Session, **kwargs):
        """Create new record"""
        instance = self.model_class(**kwargs)
        session.add(instance)
        session.flush()  # Get the ID without committing
        return instance

    def update(self, session: Session, id: int, **kwargs):
        """Update record by ID"""
        instance = self.get_by_id(session, id)
        if instance:
            for key, value in kwargs.items():
                setattr(instance, key, value)
            session.flush()
        return instance

    def delete(self, session: Session, id: int):
        """Delete record by ID"""
        instance = self.get_by_id(session, id)
        if instance:
            session.delete(instance)
            session.flush()
        return instance


class ProductRepository(BaseRepository):
    """Product-specific operations"""

    def __init__(self):
        super().__init__(Product)

    def search_products(
        self,
        session: Session,
        query: Optional[str] = None,
        category: Optional[str] = None,
        brand: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        in_stock: Optional[bool] = None,
        is_featured: Optional[bool] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[Product]:
        """Search products with various filters"""
        db_query = session.query(Product).filter(Product.is_active == True)

        if query:
            db_query = db_query.filter(
                or_(
                    Product.name.contains(query),
                    Product.description.contains(query),
                    Product.brand.contains(query)
                )
            )

        if category:
            db_query = db_query.filter(Product.category == category)

        if brand:
            db_query = db_query.filter(Product.brand == brand)

        if min_price is not None:
            db_query = db_query.filter(Product.price >= min_price)

        if max_price is not None:
            db_query = db_query.filter(Product.price <= max_price)

        if in_stock is not None:
            db_query = db_query.filter(Product.in_stock == in_stock)

        if is_featured is not None:
            db_query = db_query.filter(Product.is_featured == is_featured)

        return db_query.order_by(desc(Product.created_at)).offset(skip).limit(limit).all()

    def get_featured_products(self, session: Session, limit: int = 10) -> List[Product]:
        """Get featured products"""
        return session.query(Product).filter(
            and_(Product.is_active == True, Product.is_featured == True)
        ).order_by(desc(Product.rating)).limit(limit).all()

    def get_products_by_category(self, session: Session, category: str, limit: int = 20) -> List[Product]:
        """Get products by category"""
        return session.query(Product).filter(
            and_(Product.category == category, Product.is_active == True)
        ).order_by(desc(Product.created_at)).limit(limit).all()

    def get_similar_products(self, session: Session, product_id: int, limit: int = 5) -> List[Product]:
        """Get similar products based on category and price range"""
        product = self.get_by_id(session, product_id)
        if not product:
            return []

        price_range = 0.2  # 20% price range
        min_price = float(product.price) * (1 - price_range)
        max_price = float(product.price) * (1 + price_range)

        return session.query(Product).filter(
            and_(
                Product.id != product_id,
                Product.category == product.category,
                Product.price.between(min_price, max_price),
                Product.is_active == True
            )
        ).limit(limit).all()

    def update_rating(self, session: Session, product_id: int):
        """Update product rating based on reviews"""
        avg_rating = session.query(func.avg(ProductReview.rating)).filter(
            ProductReview.product_id == product_id
        ).scalar()

        rating_count = session.query(func.count(ProductReview.id)).filter(
            ProductReview.product_id == product_id
        ).scalar()

        product = self.get_by_id(session, product_id)
        if product:
            product.rating = round(float(avg_rating), 2) if avg_rating else None
            product.rating_count = rating_count
            session.flush()


class CategoryRepository(BaseRepository):
    """Category-specific operations"""

    def __init__(self):
        super().__init__(Category)

    def get_active_categories(self, session: Session) -> List[Category]:
        """Get all active categories"""
        return session.query(Category).filter(
            Category.is_active == True
        ).order_by(Category.sort_order, Category.name).all()

    def get_by_slug(self, session: Session, slug: str) -> Optional[Category]:
        """Get category by slug"""
        return session.query(Category).filter(Category.slug == slug).first()

    def get_category_tree(self, session: Session) -> List[Category]:
        """Get category hierarchy"""
        return session.query(Category).filter(
            and_(Category.is_active == True, Category.parent_id.is_(None))
        ).order_by(Category.sort_order, Category.name).all()


class UserRepository(BaseRepository):
    """User-specific operations"""

    def __init__(self):
        super().__init__(User)

    def get_by_email(self, session: Session, email: str) -> Optional[User]:
        """Get user by email"""
        return session.query(User).filter(User.email == email).first()

    def get_by_username(self, session: Session, username: str) -> Optional[User]:
        """Get user by username"""
        return session.query(User).filter(User.username == username).first()


class ProductReviewRepository(BaseRepository):
    """Product review-specific operations"""

    def __init__(self):
        super().__init__(ProductReview)

    def get_product_reviews(
        self,
        session: Session,
        product_id: int,
        skip: int = 0,
        limit: int = 10
    ) -> List[ProductReview]:
        """Get reviews for a product"""
        return session.query(ProductReview).filter(
            ProductReview.product_id == product_id
        ).order_by(desc(ProductReview.created_at)).offset(skip).limit(limit).all()

    def get_user_reviews(
        self,
        session: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 10
    ) -> List[ProductReview]:
        """Get reviews by a user"""
        return session.query(ProductReview).filter(
            ProductReview.user_id == user_id
        ).order_by(desc(ProductReview.created_at)).offset(skip).limit(limit).all()

    def create_review(
        self,
        session: Session,
        product_id: int,
        user_id: int,
        rating: int,
        title: Optional[str] = None,
        content: Optional[str] = None
    ) -> ProductReview:
        """Create a new product review"""
        review = self.create(
            session,
            product_id=product_id,
            user_id=user_id,
            rating=rating,
            title=title,
            content=content
        )

        # Update product rating
        product_repo = ProductRepository()
        product_repo.update_rating(session, product_id)

        return review
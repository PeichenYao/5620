"""
Natural Language Search Service
Provides AI-powered product search using entity extraction and relevance ranking
"""

import sqlite3
import json
import logging
from typing import Dict, List, Optional, Any
from llm_module import get_llm_instance

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NaturalSearchService:
    """Service for natural language product search using AI"""

    def __init__(self):
        """Initialize the natural search service"""
        self.llm = get_llm_instance()
        self.db_path = 'ecommerce.db'

    def _load_template(self, template_path: str) -> str:
        """Load template from file"""
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error loading template {template_path}: {e}")
            raise

    def extract_entities(self, user_query: str) -> Optional[Dict[str, Any]]:
        """
        Extract entities from user query using Gemini

        Args:
            user_query (str): Natural language query from user

        Returns:
            Optional[Dict[str, Any]]: Extracted entities or None if extraction fails
        """
        try:
            # Load entity extraction template
            template = self._load_template('templates/gemini/entity_extraction.template')

            # Format template with user query
            prompt = template.format(user_query=user_query)

            # Generate response using LLM
            response = self.llm.generate_text(prompt, temperature=0.3, max_tokens=1024)

            if not response:
                logger.error("No response from LLM for entity extraction")
                return None

            # Parse JSON response
            try:
                # Remove markdown code blocks if present
                cleaned_response = response.strip()
                if cleaned_response.startswith('```json'):
                    cleaned_response = cleaned_response[7:]  # Remove ```json
                if cleaned_response.startswith('```'):
                    cleaned_response = cleaned_response[3:]   # Remove ```
                if cleaned_response.endswith('```'):
                    cleaned_response = cleaned_response[:-3]  # Remove ```
                cleaned_response = cleaned_response.strip()

                entities = json.loads(cleaned_response)
                logger.info(f"Successfully extracted entities: {entities}")
                return entities
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM response as JSON: {e}")
                logger.error(f"Raw response: {response}")
                logger.error(f"Cleaned response: {cleaned_response if 'cleaned_response' in locals() else 'N/A'}")
                return None

        except Exception as e:
            logger.error(f"Error in entity extraction: {e}")
            return None

    def expand_search_terms(self, product_type: str) -> List[str]:
        """
        Expand product type into multiple search terms with priority levels

        Args:
            product_type (str): Product type from entity extraction

        Returns:
            List[str]: List of search terms ordered by priority (highest first)
        """
        if not product_type:
            return []

        terms = []
        product_type = product_type.lower().strip()

        # If contains spaces, split into multiple terms
        if ' ' in product_type:
            # Original compound term (highest priority)
            terms.append(product_type)

            # Individual words from compound term
            words = product_type.split()
            for word in words:
                if word not in terms:
                    terms.append(word)
        else:
            # Single term
            terms.append(product_type)

        return terms

    def find_category_matches(self, product_type: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Find products by searching in category and subcategory fields first

        Args:
            product_type (str): Product type to search for
            limit (int): Maximum number of products to return

        Returns:
            List[Dict[str, Any]]: List of products matching category criteria
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Expand search terms
            search_terms = self.expand_search_terms(product_type)

            # Build category and subcategory search query
            category_conditions = []
            category_params = []

            for term in search_terms:
                # Search in category and subcategory with higher weight
                category_conditions.append("(LOWER(category) LIKE ? OR LOWER(subcategory) LIKE ?)")
                category_params.extend([f"%{term}%", f"%{term}%"])

            if category_conditions:
                category_query = f"""
                    SELECT id, name, description, price, category, subcategory,
                           brand, image_url, rating, rating_count, in_stock,
                           features, tags, specifications
                    FROM products
                    WHERE is_active = 1 AND ({' OR '.join(category_conditions)})
                    ORDER BY rating DESC, rating_count DESC
                    LIMIT ?
                """
                category_params.append(limit)

                cursor.execute(category_query, category_params)
                products = cursor.fetchall()

                # Convert to list of dictionaries and parse JSON fields
                category_matches = []
                for product in products:
                    product_dict = dict(product)

                    # Parse JSON fields
                    for field in ['features', 'tags', 'specifications']:
                        if product_dict[field]:
                            try:
                                if field == 'features':
                                    try:
                                        product_dict[field] = json.loads(product_dict[field])
                                    except:
                                        product_dict[field] = [product_dict[field]]
                                else:
                                    product_dict[field] = json.loads(product_dict[field])
                            except json.JSONDecodeError:
                                if field == 'features':
                                    product_dict[field] = [product_dict[field]]
                                else:
                                    product_dict[field] = {}
                        else:
                            if field == 'features':
                                product_dict[field] = []
                            else:
                                product_dict[field] = {}

                    # High match weight for category/subcategory matches
                    product_dict['match_weight'] = 1.0
                    product_dict['search_level'] = 'Category/Subcategory Match'

                    category_matches.append(product_dict)

                conn.close()
                logger.info(f"Found {len(category_matches)} products by category/subcategory matching")
                return category_matches

            conn.close()
            return []

        except Exception as e:
            logger.error(f"Error finding category matches: {e}")
            return []

    def calculate_match_weight(self, product: Dict[str, Any], search_terms: List[str], original_product_type: str) -> float:
        """
        Calculate match weight for a product based on search term precision

        Args:
            product (Dict[str, Any]): Product data
            search_terms (List[str]): List of search terms used
            original_product_type (str): Original product type from AI

        Returns:
            float: Match weight (0.0 to 1.0)
        """
        if not original_product_type:
            return 1.0

        weight = 0.0
        product_text = f"{product.get('name', '')} {product.get('description', '')} {product.get('category', '')} {product.get('subcategory', '')}".lower()

        # Check for exact match of original product type (highest weight)
        if original_product_type.lower() in product_text:
            weight = 1.0
        else:
            # Check for individual word matches
            words = original_product_type.lower().split()
            matched_words = 0
            for word in words:
                if word in product_text:
                    matched_words += 1

            # Calculate weight based on word match ratio
            if words:
                weight = matched_words / len(words)
            else:
                weight = 0.0

        return min(weight, 1.0)

    def search_candidates(self, entities: Dict[str, Any], limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for candidate products using extracted entities with progressive strategy
        """
        candidates = []

        # Level 0: Category/Subcategory优先匹配 (针对laptop bags等复合词)
        if entities.get('product_type'):
            category_candidates = self.find_category_matches(entities['product_type'], limit)
            if category_candidates:
                candidates.extend(category_candidates)
                logger.info(f"Category/subcategory match found: {len(category_candidates)} products")

                # 如果category匹配足够多，直接使用这些结果
                if len(candidates) >= limit:
                    return candidates[:limit]

        # Level 1: Exact match with product type, brand, features, price range
        level1_limit = limit - len(candidates)
        level1_candidates = self._search_level_strict(entities, level1_limit)
        candidates.extend(level1_candidates)

        if len(candidates) >= limit:
            return candidates[:limit]

        # Level 2: Relax brand requirement
        level2_limit = limit - len(candidates)
        level2_candidates = self._search_level_no_brand(entities, level2_limit)
        candidates.extend(level2_candidates)

        if len(candidates) >= limit:
            return candidates[:limit]

        # Level 3: Relax price requirement
        level3_limit = limit - len(candidates)
        level3_candidates = self._search_level_no_price(entities, level3_limit)
        candidates.extend(level3_candidates)

        if len(candidates) >= limit:
            return candidates[:limit]

        # Level 4: Basic search with just product type and features
        level4_limit = limit - len(candidates)
        level4_candidates = self._search_level_basic(entities, level4_limit)
        candidates.extend(level4_candidates)

        return candidates[:limit]

    def rank_products(self, user_query: str, entities: Dict[str, Any], candidates: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        Rank products based on relevance using Gemini

        Args:
            user_query (str): Original user query
            entities (Dict[str, Any]): Extracted entities
            candidates (List[Dict[str, Any]]): Candidate products

        Returns:
            Optional[Dict[str, Any]]: Ranking results or None if ranking fails
        """
        # Handle empty candidates list
        if not candidates:
            logger.info("No candidates to rank")
            return {
                'ranked_products': [],
                'search_strategy': 'no products found',
                'key_factors': ['no matching products in database']
            }

        try:
            # Load relevance ranking template
            template = self._load_template('templates/gemini/relevance_ranking.template')

            # Format product list for template
            product_list = []
            for i, product in enumerate(candidates):
                product_info = {
                    'id': product['id'],
                    'name': product['name'],
                    'description': product['description'],
                    'price': product['price'],
                    'category': product['category'],
                    'brand': product['brand'],
                    'features': product['features'] if isinstance(product['features'], list) else [],
                    'rating': product['rating'],
                    'stock': product['in_stock']
                }
                product_list.append(product_info)

            # Convert to JSON string for template
            product_list_json = json.dumps(product_list, indent=2, ensure_ascii=False)
            entities_json = json.dumps(entities, indent=2, ensure_ascii=False)

            # Format template with inputs
            prompt = template.format(
                user_query=user_query,
                extracted_entities=entities_json,
                product_list=product_list_json
            )

            # Generate response using LLM
            response = self.llm.generate_text(prompt, temperature=0.3, max_tokens=2048)

            if not response:
                logger.error("No response from LLM for relevance ranking")
                return None

            # Parse JSON response
            try:
                # Remove markdown code blocks if present
                cleaned_response = response.strip()
                if cleaned_response.startswith('```json'):
                    cleaned_response = cleaned_response[7:]  # Remove ```json
                if cleaned_response.startswith('```'):
                    cleaned_response = cleaned_response[3:]   # Remove ```
                if cleaned_response.endswith('```'):
                    cleaned_response = cleaned_response[:-3]  # Remove ```
                cleaned_response = cleaned_response.strip()

                ranking_result = json.loads(cleaned_response)
                logger.info(f"Successfully ranked products")
                return ranking_result
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM ranking response as JSON: {e}")
                logger.error(f"Raw response: {response}")
                logger.error(f"Cleaned response: {cleaned_response if 'cleaned_response' in locals() else 'N/A'}")
                return None

        except Exception as e:
            logger.error(f"Error in product ranking: {e}")
            return None

    def natural_search(self, user_query: str) -> Dict[str, Any]:
        """
        Perform complete natural language search

        Args:
            user_query (str): Natural language query from user

        Returns:
            Dict[str, Any]: Search results with rankings and reasoning
        """
        try:
            logger.info(f"Starting natural search for query: {user_query}")

            # Step 1: Extract entities
            entities = self.extract_entities(user_query)
            if not entities:
                return {
                    'success': False,
                    'error': 'entity_extraction_failed',
                    'message': 'Failed to extract search entities from your query'
                }

            # Step 2: Search candidates
            candidates = self.search_candidates(entities, limit=10)
            if not candidates:
                return {
                    'success': True,
                    'query': user_query,
                    'entities': entities,
                    'ranked_products': [],
                    'search_strategy': 'no products found',
                    'key_factors': ['no matching products in database']
                }

            # Step 3: Rank products
            ranking_result = self.rank_products(user_query, entities, candidates)
            if not ranking_result:
                # Fallback: return candidates with basic ranking
                return {
                    'success': True,
                    'query': user_query,
                    'entities': entities,
                    'ranked_products': [
                        {
                            'product': candidate,
                            'relevance_score': 0.5,
                            'reasoning': 'Basic relevance matching - no AI ranking available'
                        }
                        for candidate in candidates
                    ],
                    'search_strategy': 'fallback_keyword_matching',
                    'key_factors': ['name', 'description', 'category']
                }

            # Step 4: Merge ranking with product details
            ranked_results = []
            product_lookup = {str(p['id']): p for p in candidates}

            for ranked_item in ranking_result.get('ranked_products', []):
                product_id = str(ranked_item.get('product_id'))
                if product_id in product_lookup:
                    ranked_results.append({
                        'product': product_lookup[product_id],
                        'relevance_score': ranked_item.get('relevance_score', 0.0),
                        'reasoning': ranked_item.get('reasoning', 'No reasoning provided')
                    })

            return {
                'success': True,
                'query': user_query,
                'entities': entities,
                'ranked_products': ranked_results,
                'search_strategy': ranking_result.get('search_strategy', 'AI-powered relevance ranking'),
                'key_factors': ranking_result.get('key_factors', [])
            }

        except Exception as e:
            logger.error(f"Error in natural search: {e}")
            return {
                'success': False,
                'error': 'search_failed',
                'message': 'Natural search failed. Please try again.'
            }

    def _search_level_strict(self, entities: Dict[str, Any], limit: int) -> List[Dict[str, Any]]:
        """Level 1: Strict search with all conditions"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            conditions = ["is_active = 1"]
            params = []

            # Expand product type
            search_terms = []
            if entities.get('product_type'):
                expanded_terms = self.expand_search_terms(entities['product_type'])
                search_terms.extend(expanded_terms)

            # Add brand
            brand = entities.get('brand')
            min_price = entities.get('min_price')
            max_price = entities.get('max_price')
            features = entities.get('features', [])

            # Build search conditions
            if search_terms:
                search_conditions = []
                for term in search_terms:
                    search_conditions.append("(LOWER(name) LIKE ? OR LOWER(description) LIKE ? OR LOWER(brand) LIKE ? OR LOWER(features) LIKE ? OR LOWER(tags) LIKE ? OR LOWER(category) LIKE ? OR LOWER(subcategory) LIKE ?)")
                    search_term = f"%{term.lower()}%"
                    params.extend([search_term] * 7)
                conditions.append(f"({' OR '.join(search_conditions)})")

            # Add brand filter
            if brand:
                conditions.append("LOWER(brand) LIKE ?")
                params.append(f"%{brand.lower()}%")

            # Add price filters
            if min_price is not None:
                conditions.append("price >= ?")
                params.append(float(min_price))
            if max_price is not None:
                conditions.append("price <= ?")
                params.append(float(max_price))

            # Add feature filters
            if features:
                for feature in features:
                    conditions.append("(LOWER(features) LIKE ? OR LOWER(description) LIKE ?)")
                    feature_term = f"%{feature.lower()}%"
                    params.extend([feature_term, feature_term])

            query = f"""
                SELECT id, name, description, price, category, subcategory,
                       brand, image_url, rating, rating_count, in_stock,
                       features, tags, specifications
                FROM products
                WHERE {' AND '.join(conditions)}
                ORDER BY rating DESC, rating_count DESC
                LIMIT ?
            """
            params.append(limit)

            cursor.execute(query, params)
            products = cursor.fetchall()
            conn.close()

            return self._process_products(products, search_terms, entities.get('product_type'))

        except Exception as e:
            logger.error(f"Error in level 1 search: {e}")
            return []

    def _search_level_no_brand(self, entities: Dict[str, Any], limit: int) -> List[Dict[str, Any]]:
        """Level 2: Search without brand filter"""
        try:
            # Create entities copy without brand
            entities_no_brand = entities.copy()
            entities_no_brand['brand'] = None

            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            conditions = ["is_active = 1"]
            params = []

            # Expand product type
            search_terms = []
            if entities.get('product_type'):
                expanded_terms = self.expand_search_terms(entities['product_type'])
                search_terms.extend(expanded_terms)

            min_price = entities.get('min_price')
            max_price = entities.get('max_price')
            features = entities.get('features', [])

            # Build search conditions
            if search_terms:
                search_conditions = []
                for term in search_terms:
                    search_conditions.append("(LOWER(name) LIKE ? OR LOWER(description) LIKE ? OR LOWER(brand) LIKE ? OR LOWER(features) LIKE ? OR LOWER(tags) LIKE ? OR LOWER(category) LIKE ? OR LOWER(subcategory) LIKE ?)")
                    search_term = f"%{term.lower()}%"
                    params.extend([search_term] * 7)
                conditions.append(f"({' OR '.join(search_conditions)})")

            # Add price filters (but not brand)
            if min_price is not None:
                conditions.append("price >= ?")
                params.append(float(min_price))
            if max_price is not None:
                conditions.append("price <= ?")
                params.append(float(max_price))

            # Add feature filters
            if features:
                for feature in features:
                    conditions.append("(LOWER(features) LIKE ? OR LOWER(description) LIKE ?)")
                    feature_term = f"%{feature.lower()}%"
                    params.extend([feature_term, feature_term])

            query = f"""
                SELECT id, name, description, price, category, subcategory,
                       brand, image_url, rating, rating_count, in_stock,
                       features, tags, specifications
                FROM products
                WHERE {' AND '.join(conditions)}
                ORDER BY rating DESC, rating_count DESC
                LIMIT ?
            """
            params.append(limit)

            cursor.execute(query, params)
            products = cursor.fetchall()
            conn.close()

            return self._process_products(products, search_terms, entities.get('product_type'))

        except Exception as e:
            logger.error(f"Error in level 2 search: {e}")
            return []

    def _search_level_no_price(self, entities: Dict[str, Any], limit: int) -> List[Dict[str, Any]]:
        """Level 3: Search without brand or price filters"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            conditions = ["is_active = 1"]
            params = []

            # Expand product type
            search_terms = []
            if entities.get('product_type'):
                expanded_terms = self.expand_search_terms(entities['product_type'])
                search_terms.extend(expanded_terms)

            features = entities.get('features', [])

            # Build search conditions (no brand, no price)
            if search_terms:
                search_conditions = []
                for term in search_terms:
                    search_conditions.append("(LOWER(name) LIKE ? OR LOWER(description) LIKE ? OR LOWER(brand) LIKE ? OR LOWER(features) LIKE ? OR LOWER(tags) LIKE ? OR LOWER(category) LIKE ? OR LOWER(subcategory) LIKE ?)")
                    search_term = f"%{term.lower()}%"
                    params.extend([search_term] * 7)
                conditions.append(f"({' OR '.join(search_conditions)})")

            # Add feature filters only
            if features:
                for feature in features:
                    conditions.append("(LOWER(features) LIKE ? OR LOWER(description) LIKE ?)")
                    feature_term = f"%{feature.lower()}%"
                    params.extend([feature_term, feature_term])

            query = f"""
                SELECT id, name, description, price, category, subcategory,
                       brand, image_url, rating, rating_count, in_stock,
                       features, tags, specifications
                FROM products
                WHERE {' AND '.join(conditions)}
                ORDER BY rating DESC, rating_count DESC
                LIMIT ?
            """
            params.append(limit)

            cursor.execute(query, params)
            products = cursor.fetchall()
            conn.close()

            return self._process_products(products, search_terms, entities.get('product_type'))

        except Exception as e:
            logger.error(f"Error in level 3 search: {e}")
            return []

    def _search_level_basic(self, entities: Dict[str, Any], limit: int) -> List[Dict[str, Any]]:
        """Level 4: Basic search with just product type"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            conditions = ["is_active = 1"]
            params = []

            # Expand product type
            search_terms = []
            if entities.get('product_type'):
                expanded_terms = self.expand_search_terms(entities['product_type'])
                search_terms.extend(expanded_terms)

            # Build basic search conditions
            if search_terms:
                search_conditions = []
                for term in search_terms:
                    search_conditions.append("(LOWER(name) LIKE ? OR LOWER(description) LIKE ? OR LOWER(brand) LIKE ? OR LOWER(features) LIKE ? OR LOWER(tags) LIKE ? OR LOWER(category) LIKE ? OR LOWER(subcategory) LIKE ?)")
                    search_term = f"%{term.lower()}%"
                    params.extend([search_term] * 7)
                conditions.append(f"({' OR '.join(search_conditions)})")

            query = f"""
                SELECT id, name, description, price, category, subcategory,
                       brand, image_url, rating, rating_count, in_stock,
                       features, tags, specifications
                FROM products
                WHERE {' AND '.join(conditions)}
                ORDER BY rating DESC, rating_count DESC
                LIMIT ?
            """
            params.append(limit)

            cursor.execute(query, params)
            products = cursor.fetchall()
            conn.close()

            return self._process_products(products, search_terms, entities.get('product_type'))

        except Exception as e:
            logger.error(f"Error in level 4 search: {e}")
            return []

    def _process_products(self, products: List[sqlite3.Row], search_terms: List[str], original_product_type: str) -> List[Dict[str, Any]]:
        """Process search results and calculate match weights"""
        candidates = []
        for product in products:
            product_dict = dict(product)

            # Parse JSON fields
            for field in ['features', 'tags', 'specifications']:
                if product_dict[field]:
                    try:
                        if field == 'features':
                            # features might be a JSON string or plain text
                            try:
                                product_dict[field] = json.loads(product_dict[field])
                            except:
                                # If it's not JSON, treat as plain text
                                product_dict[field] = [product_dict[field]]
                        else:
                            product_dict[field] = json.loads(product_dict[field])
                    except json.JSONDecodeError:
                        if field == 'features':
                            product_dict[field] = [product_dict[field]]
                        else:
                            product_dict[field] = []
                else:
                    if field == 'features':
                        product_dict[field] = []
                    else:
                        product_dict[field] = {}

            # Calculate match weight based on search term precision
            match_weight = self.calculate_match_weight(product_dict, search_terms, original_product_type)
            product_dict['match_weight'] = match_weight

            candidates.append(product_dict)

        return candidates


# Global service instance
natural_search_service = None


def get_natural_search_service() -> NaturalSearchService:
    """Get the global natural search service instance"""
    global natural_search_service
    if natural_search_service is None:
        natural_search_service = NaturalSearchService()
    return natural_search_service
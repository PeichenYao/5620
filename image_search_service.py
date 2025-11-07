import json
import sqlite3
from typing import Dict, List, Any, Optional
from llm_module import get_llm_instance
import os
import base64
import io
from PIL import Image

class ImageSearchService:
    def __init__(self):
        self.llm = get_llm_instance()
        self.db_path = 'ecommerce.db'
        self.template_dir = 'templates/gemini'

    def _load_template(self, template_name: str) -> str:
        """Load a template from the templates directory"""
        try:
            template_path = os.path.join(self.template_dir, template_name)
            with open(template_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error loading template {template_name}: {e}")
            return ""

    def _compress_image(self, image_data: str, max_size_mb: int = 2, max_dimension: int = 1024) -> str:
        """Compress image to reduce size while maintaining quality"""
        try:
            # Extract base64 data
            if ',' in image_data:
                header, encoded = image_data.split(',', 1)
                image_bytes = base64.b64decode(encoded)
            else:
                image_bytes = base64.b64decode(image_data)

            # Open image with PIL
            img = Image.open(io.BytesIO(image_bytes))

            # Convert to RGB if necessary (for JPEG compatibility)
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')

            # Calculate new dimensions if image is too large
            max_size = max_dimension
            if max(img.width, img.height) > max_size:
                ratio = max_size / max(img.width, img.height)
                new_width = int(img.width * ratio)
                new_height = int(img.height * ratio)
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                print(f"Resized image from {img.width}x{img.height} to {new_width}x{new_height}")

            # Compress with progressive JPEG for better compression
            output = io.BytesIO()

            # Try different quality levels to achieve target size
            quality = 85
            while quality > 10:
                output.seek(0)
                output.truncate()
                img.save(output, format='JPEG', quality=quality, optimize=True, progressive=True)

                # Check file size
                current_size = output.tell() / (1024 * 1024)  # Convert to MB
                if current_size <= max_size_mb:
                    break

                quality -= 10

            compressed_data = output.getvalue()
            print(f"Compressed image: {len(image_bytes) / (1024*1024):.2f}MB -> {len(compressed_data) / (1024*1024):.2f}MB")

            # Convert back to base64
            compressed_base64 = base64.b64encode(compressed_data).decode('utf-8')

            # Return with original header format
            if ',' in image_data:
                return f"{header},{compressed_base64}"
            else:
                return f"data:image/jpeg;base64,{compressed_base64}"

        except Exception as e:
            print(f"Error compressing image: {e}")
            return image_data  # Return original if compression fails

    def _extract_image_features(self, image_data: str) -> Dict[str, Any]:
        """Extract features from image using OpenRouter multimodal model"""
        try:
            # Load the analysis prompt template
            template = self._load_template('similar_image_search.template')
            if not template:
                return {'success': False, 'error': 'template_load_failed', 'message': 'Failed to load image analysis template'}

            # Check and compress image if needed
            print(f"Original image data length: {len(image_data)} characters")

            # Estimate image size from base64 length (base64 is ~33% larger than original)
            estimated_size_mb = len(image_data) * 0.75 / (1024 * 1024)
            print(f"Estimated image size: {estimated_size_mb:.2f}MB")

            if estimated_size_mb > 1.5:  # Compress if larger than 1.5MB
                print("Image is large, compressing...")
                image_data = self._compress_image(image_data)
                print(f"Compressed image data length: {len(image_data)} characters")

            print(f"Sending image to LLM for analysis...")
            try:
                # Use the new analyze_image method instead of generate_text
                response = self.llm.analyze_image(
                    image_data,
                    template,
                    temperature=0.3,
                    max_tokens=800
                )
            except Exception as llm_error:
                print(f"LLM generation error: {llm_error}")
                # Return a fallback response when LLM fails
                return {
                    'success': True,
                    'features': {
                        'product_type': 'unknown',
                        'main_colors': ['unknown'],
                        'material': 'unknown',
                        'key_features': ['unknown'],
                        'style': 'unknown',
                        'search_keywords': ['product', 'item', 'general']
                    }
                }

            if response:
                print(f"LLM response received: {response[:200]}...")

                try:
                    # Try to parse as JSON, handling code blocks
                    cleaned_response = response.strip()
                    if cleaned_response.startswith('```json'):
                        cleaned_response = cleaned_response[7:]  # Remove ```json
                    if cleaned_response.endswith('```'):
                        cleaned_response = cleaned_response[:-3]  # Remove ```
                    cleaned_response = cleaned_response.strip()

                    features = json.loads(cleaned_response)
                    print(f"Successfully parsed JSON features: {features}")
                    return {'success': True, 'features': features}
                except json.JSONDecodeError as e:
                    print(f"JSON decode error: {e}")
                    print(f"Raw response: {response}")
                    # If not JSON, try to extract features from text
                    return {'success': True, 'features': {'raw_response': response}}
            else:
                print("No response from LLM")
                return {'success': False, 'error': 'llm_failed', 'message': 'Failed to analyze image'}

        except Exception as e:
            print(f"Image feature extraction error: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': 'extraction_failed', 'message': 'Failed to extract image features'}

    def _search_similar_products(self, features: Dict[str, Any]) -> List[Dict]:
        """Search for products similar to extracted image features"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Extract search terms from features
            search_terms = []

            if 'product_type' in features:
                search_terms.append(features['product_type'])

            if 'search_keywords' in features and isinstance(features['search_keywords'], list):
                search_terms.extend(features['search_keywords'])

            if 'main_colors' in features and isinstance(features['main_colors'], list):
                search_terms.extend([f"{color} color" for color in features['main_colors']])

            if 'material' in features:
                search_terms.append(features['material'])

            # Build search query
            base_query = """
                SELECT id, name, description, price, category, subcategory,
                       brand, image_url, rating, rating_count, in_stock,
                       features, tags
                FROM products
                WHERE is_active = 1
            """

            params = []
            conditions = []

            if search_terms:
                # Create search conditions for each term
                for term in search_terms[:5]:  # Limit to avoid too many conditions
                    if term.strip():
                        conditions.append("""
                            (name LIKE ? OR description LIKE ? OR brand LIKE ? OR
                             category LIKE ? OR subcategory LIKE ? OR tags LIKE ?)
                        """)
                        search_term = f"%{term.strip()}%"
                        params.extend([search_term] * 6)

            if conditions:
                base_query += " AND (" + " OR ".join(conditions) + ")"

            # Order by rating and limit results
            base_query += " ORDER BY rating DESC, rating_count DESC LIMIT 10"

            cursor.execute(base_query, params)
            products = cursor.fetchall()

            # Convert to list of dictionaries
            results = []
            for product in products:
                product_dict = dict(product)

                # Parse JSON fields
                if product_dict['tags']:
                    try:
                        product_dict['tags'] = json.loads(product_dict['tags'])
                    except:
                        product_dict['tags'] = []
                else:
                    product_dict['tags'] = []

                if product_dict['features']:
                    try:
                        product_dict['features'] = json.loads(product_dict['features'])
                    except:
                        product_dict['features'] = []
                else:
                    product_dict['features'] = []

                # Add title field for compatibility
                product_dict['title'] = product_dict['name']
                results.append(product_dict)

            conn.close()
            return results

        except Exception as e:
            print(f"Database search error: {e}")
            return []

    def _rank_products(self, image_features: Dict[str, Any], candidate_products: List[Dict]) -> Dict[str, Any]:
        """Rank products based on similarity to image features"""
        try:
            if not candidate_products:
                return {
                    'success': False,
                    'error': 'no_candidates',
                    'message': 'No similar products found'
                }

            template = self._load_template('product_ranking.template')
            if not template:
                return {
                    'success': False,
                    'error': 'template_load_failed',
                    'message': 'Failed to load ranking template'
                }

            # Format features and products for template
            features_json = json.dumps(image_features, indent=2)
            products_json = json.dumps(candidate_products, indent=2)

            prompt = template
            prompt = prompt.replace('{image_features}', features_json)
            prompt = prompt.replace('{candidate_products}', products_json)
            prompt = prompt.replace('{max_results}', str(min(5, len(candidate_products))))

            response = self.llm.generate_text(
                prompt,
                temperature=0.4,
                max_tokens=1200
            )

            if response:
                try:
                    # Clean response from code blocks
                    cleaned_response = response.strip()
                    if cleaned_response.startswith('```json'):
                        cleaned_response = cleaned_response[7:]
                    if cleaned_response.endswith('```'):
                        cleaned_response = cleaned_response[:-3]
                    cleaned_response = cleaned_response.strip()

                    ranking_result = json.loads(cleaned_response)

                    # Match ranked products with full product data
                    ranked_results = []
                    product_map = {p['id']: p for p in candidate_products}

                    for ranked_item in ranking_result.get('ranked_products', []):
                        product_id = ranked_item.get('product_id')
                        if product_id in product_map:
                            ranked_results.append({
                                'product': product_map[product_id],
                                'score': ranked_item.get('score', 0.0),
                                'reasoning': ranked_item.get('reasoning', ''),
                                'rank': ranked_item.get('rank', 0),
                                'confidence': ranked_item.get('confidence', 0.0)
                            })

                    return {
                        'success': True,
                        'ranked_products': ranked_results,
                        'ranking_criteria': ranking_result.get('ranking_criteria', [])
                    }

                except json.JSONDecodeError as e:
                    print(f"JSON decode error in ranking: {e}")
                    # Fallback: return products in original order
                    ranked_results = []
                    for i, product in enumerate(candidate_products[:5]):
                        ranked_results.append({
                            'product': product,
                            'score': 0.8 - (i * 0.1),
                            'reasoning': 'Product matches visual characteristics',
                            'rank': i + 1,
                            'confidence': 0.7
                        })

                    return {
                        'success': True,
                        'ranked_products': ranked_results,
                        'ranking_criteria': ['visual_similarity', 'category_match']
                    }
            else:
                return {
                    'success': False,
                    'error': 'llm_failed',
                    'message': 'Failed to rank products'
                }

        except Exception as e:
            print(f"Product ranking error: {e}")
            return {
                'success': False,
                'error': 'ranking_failed',
                'message': 'Failed to rank search results'
            }

    def image_search(self, image_data: str) -> Dict[str, Any]:
        """Main image search function"""
        try:
            # Step 1: Extract features from image
            extraction_result = self._extract_image_features(image_data)
            if not extraction_result['success']:
                return extraction_result

            image_features = extraction_result['features']

            # Step 2: Search for similar products
            candidate_products = self._search_similar_products(image_features)

            if not candidate_products:
                return {
                    'success': False,
                    'error': 'no_products_found',
                    'message': 'No similar products found in our catalog'
                }

            # Step 3: Rank products based on visual similarity
            ranking_result = self._rank_products(image_features, candidate_products)

            if not ranking_result['success']:
                return ranking_result

            # Step 4: Format final response
            return {
                'success': True,
                'results': ranking_result['ranked_products'],
                'search_strategy': 'AI-powered visual search and ranking',
                'key_factors': [
                    image_features.get('product_type', 'Unknown product'),
                    f"Colors: {', '.join(image_features.get('main_colors', []))}",
                    f"Style: {image_features.get('style', 'General')}",
                    f"Material: {image_features.get('material', 'Various')}"
                ],
                'image_features': image_features,
                'ranking_criteria': ranking_result.get('ranking_criteria', [])
            }

        except Exception as e:
            print(f"Image search service error: {e}")
            return {
                'success': False,
                'error': 'service_error',
                'message': 'Image search service encountered an error'
            }

# Global service instance
_image_search_service = None

def get_image_search_service():
    """Get the global image search service instance"""
    global _image_search_service
    if _image_search_service is None:
        _image_search_service = ImageSearchService()
    return _image_search_service
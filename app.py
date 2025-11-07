from flask import Flask, jsonify, request, render_template, session, redirect, url_for, g
from config import Config
import sqlite3
import json
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import pytz
import re
import uuid
import threading
from llm_module import get_llm_instance
from natural_search_service import get_natural_search_service
from image_search_service import get_image_search_service
from complaint_scorer import get_complaint_scorer
from delivery_detection_service import get_delivery_detection_service
from logistics_service import get_logistics_service
from price_analysis_service import get_price_analysis_service, start_price_analysis_scheduler
from competitor_service import get_competitor_service
from market_trends_service import get_market_trends_service

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config.from_object(Config)
app.secret_key = 'your-secret-key-here-change-in-production'  # Change this in production

# Configure Sydney timezone
SYDNEY_TZ = pytz.timezone('Australia/Sydney')

def get_sydney_time():
    """Get current time in Sydney timezone"""
    return datetime.now(SYDNEY_TZ)

def get_sydney_datetime():
    """Get timezone-aware datetime in Sydney timezone"""
    return datetime.now(SYDNEY_TZ)

def utc_to_sydney(utc_dt):
    """Convert UTC datetime to Sydney timezone"""
    return pytz.utc.localize(utc_dt).astimezone(SYDNEY_TZ)

def init_database_timezone():
    """Initialize database with Sydney timezone settings"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Set SQLite timezone to Sydney
        cursor.execute("PRAGMA timezone = 'Australia/Sydney'")

        # Create a custom function for Sydney datetime
        def sydney_datetime():
            return datetime.now(SYDNEY_TZ).strftime('%Y-%m-%d %H:%M:%S')

        cursor.execute("PRAGMA user_version = 1")
        conn.commit()
        conn.close()

        print("✅ Database timezone initialized to Sydney (AEDT)")

    except Exception as e:
        print(f"❌ Error initializing database timezone: {e}")

def get_sydney_db_time():
    """Get current Sydney time formatted for database storage"""
    return datetime.now(SYDNEY_TZ).strftime('%Y-%m-%d %H:%M:%S')

def score_complaint_async(complaint_uuid: str, complaint_text: str):
    """
    Asynchronously score a complaint using AI

    Args:
        complaint_uuid (str): UUID of the complaint
        complaint_text (str): Text content of the complaint
    """
    try:
        print(f"Starting AI scoring for complaint {complaint_uuid}")

        # Get the complaint scorer
        scorer = get_complaint_scorer()

        # Score the complaint
        scoring_result = scorer.score_complaint(complaint_uuid, complaint_text)

        if scoring_result and scoring_result.get('uuid') == complaint_uuid:
            # Update the complaint score in database
            conn = sqlite3.connect('ecommerce.db')
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE complaints
                SET score = ?, updated_at = ?
                WHERE uuid = ?
            """, (scoring_result.get('score'), get_sydney_datetime(), complaint_uuid))

            conn.commit()
            conn.close()

            print(f"Successfully scored complaint {complaint_uuid}: score={scoring_result.get('score')}")
        else:
            print(f"Failed to score complaint {complaint_uuid}")

    except Exception as e:
        print(f"Error in async complaint scoring for {complaint_uuid}: {e}")

def validate_username(username):
    """Validate username format"""
    if not username or len(username) < 3:
        return False, "Username must be at least 3 characters long"

    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "Username can only contain letters, numbers, and underscores"

    return True, "Valid username"

def validate_password(password):
    """Validate password format"""
    if not password or len(password) < 6:
        return False, "Password must be at least 6 characters long"

    return True, "Valid password"

def user_exists(username):
    """Check if user already exists"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        return user is not None
    except Exception as e:
        print(f"Error checking user existence: {e}")
        return False

def create_user(username, password, user_type='customer'):
    """Create a new user"""
    try:
        # Validate inputs
        username_valid, username_msg = validate_username(username)
        if not username_valid:
            return False, username_msg

        password_valid, password_msg = validate_password(password)
        if not password_valid:
            return False, password_msg

        # Validate user type
        if user_type not in ['customer', 'merchant']:
            return False, "Invalid user type. Must be 'customer' or 'merchant'."

        # Check if user already exists
        if user_exists(username):
            return False, "Username already exists. Please choose another one."

        # Hash password
        password_hash = generate_password_hash(password)

        # Create user with email as username@domain.com
        email = f"{username}@aiecommerce.local"

        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Insert user with first_name as username and no last_name
        cursor.execute("""
            INSERT INTO users (email, username, password_hash, first_name, last_name, user_type, is_active, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)
        """, (email, username, password_hash, username, "", user_type, get_sydney_datetime(), get_sydney_datetime()))

        user_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return True, f"User {username} created successfully"

    except Exception as e:
        print(f"Error creating user: {e}")
        return False, "Failed to create user. Please try again."

def authenticate_user(username, password):
    """Authenticate user credentials"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, username, password_hash, is_active
            FROM users
            WHERE username = ?
        """, (username,))

        user = cursor.fetchone()
        conn.close()

        if not user:
            return False, "Invalid username or password"

        user_id, db_username, password_hash, is_active = user

        if not is_active:
            return False, "Account is deactivated"

        if not check_password_hash(password_hash, password):
            return False, "Invalid username or password"

        # Update last login
        try:
            conn = sqlite3.connect('ecommerce.db')
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET last_login = ? WHERE id = ?", (get_sydney_datetime(), user_id))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error updating last login: {e}")

        return True, {
            'user_id': user_id,
            'username': db_username
        }

    except Exception as e:
        print(f"Error authenticating user: {e}")
        return False, "Authentication failed. Please try again."

def create_product_qa_prompt(question, product, history):
    """Create a context-aware prompt for product Q&A"""

    # Format product information
    product_info = f"""
Product Information:
- Name: {product.get('title', product.get('name', 'Unknown'))}
- Brand: {product.get('brand', 'Unknown')}
- Price: ${product.get('price', 'N/A')}
- Category: {product.get('category', 'N/A')}
- Subcategory: {product.get('subcategory', 'N/A')}
- Description: {product.get('description', 'No description available')}
"""

    # Add features if available
    if product.get('features'):
        features_str = ', '.join(product['features']) if isinstance(product['features'], list) else str(product['features'])
        product_info += f"- Features: {features_str}\n"

    # Add tags if available
    if product.get('tags'):
        tags_str = ', '.join(product['tags']) if isinstance(product['tags'], list) else str(product['tags'])
        product_info += f"- Tags: {tags_str}\n"

    # Add rating if available
    if product.get('rating'):
        product_info += f"- Rating: {product['rating']}/5"
        if product.get('rating_count'):
            product_info += f" ({product['rating_count']} reviews)"
        product_info += "\n"

    # Add stock status
    if product.get('in_stock') is not None:
        stock_status = "In Stock" if product['in_stock'] else "Out of Stock"
        product_info += f"- Availability: {stock_status}\n"

    # Format conversation history
    history_context = ""
    if history:
        history_context = "\nConversation History:\n"
        for i, msg in enumerate(history[-6:]):  # Include last 6 messages for context
            role = "User" if msg['role'] == 'user' else "Assistant"
            history_context += f"{role}: {msg['content']}\n"
        history_context += "\n"

    # Create the final prompt
    prompt = f"""You are a helpful customer service assistant specializing in product information and recommendations. You have detailed knowledge about the following product:

{product_info}
{history_context}
Current Question: {question}

Please provide a helpful, accurate, and detailed answer to the customer's question about this product. Follow these guidelines:

1. Be specific and reference the actual product details when relevant
2. If you don't know something or if information isn't available, be honest about it
3. Provide helpful suggestions or alternatives when appropriate
4. Keep responses conversational but informative
5. If the question is about pricing, availability, or shipping policies that aren't specified, acknowledge this limitation
6. Use markdown formatting for better readability when appropriate

Respond in a friendly, professional manner as if you were a knowledgeable sales assistant."""

    return prompt

@app.route('/')
def index():
    """Main page route"""
    return render_template('index.html')

@app.route('/login')
def login():
    """Login page route"""
    return render_template('login.html')

@app.route('/register')
def register():
    """Register page route"""
    return render_template('register.html')

@app.route('/debug')
def debug():
    """Debug page for testing LLM functionality"""
    return render_template('debug.html')

@app.route('/test-upload')
def test_upload():
    """Test image upload functionality"""
    return app.send_static_file('test_upload.html')

@app.route('/api/register', methods=['POST'])
def api_register():
    """User registration API endpoint"""
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'message': 'No data provided'
            }), 400

        username = data.get('username', '').strip()
        password = data.get('password', '')
        user_type = data.get('user_type', 'customer').strip().lower()

        # Validate required fields
        if not username:
            return jsonify({
                'success': False,
                'message': 'Username is required'
            }), 400

        if not password:
            return jsonify({
                'success': False,
                'message': 'Password is required'
            }), 400

        # Validate user type
        if user_type not in ['customer', 'merchant']:
            return jsonify({
                'success': False,
                'message': 'Invalid user type. Must be customer or merchant.'
            }), 400

        # Create user
        success, message = create_user(username, password, user_type)

        if success:
            return jsonify({
                'success': True,
                'message': message
            })
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400

    except Exception as e:
        print(f"Registration API error: {e}")
        return jsonify({
            'success': False,
            'message': 'Registration failed. Please try again later.'
        }), 500

@app.route('/api/login', methods=['POST'])
def api_login():
    """User login API endpoint"""
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'message': 'No data provided'
            }), 400

        username = data.get('username', '').strip()
        password = data.get('password', '')

        # Validate required fields
        if not username:
            return jsonify({
                'success': False,
                'message': 'Username is required'
            }), 400

        if not password:
            return jsonify({
                'success': False,
                'message': 'Password is required'
            }), 400

        # Authenticate user
        success, result = authenticate_user(username, password)

        if success:
            # Get full user info including user_type
            try:
                conn = sqlite3.connect('ecommerce.db')
                cursor = conn.cursor()
                cursor.execute("SELECT user_type FROM users WHERE id = ?", (result['user_id'],))
                user_type_row = cursor.fetchone()
                conn.close()

                user_type = user_type_row[0] if user_type_row else 'customer'
                result['user_type'] = user_type

                # Store user info in session
                session['user_id'] = result['user_id']
                session['username'] = result['username']
                session['user_type'] = user_type
                session.permanent = True

            except Exception as e:
                print(f"Error getting user type: {e}")
                result['user_type'] = 'customer'
                session['user_type'] = 'customer'

            # Check if user needs to complete survey (only for customers)
            needs_survey = False
            if user_type == 'customer':
                needs_survey = not check_user_survey_status(result['user_id'])

            return jsonify({
                'success': True,
                'message': 'Login successful',
                'user': result,
                'needs_survey': needs_survey
            })
        else:
            return jsonify({
                'success': False,
                'message': result
            }), 401

    except Exception as e:
        print(f"Login API error: {e}")
        return jsonify({
            'success': False,
            'message': 'Login failed. Please try again later.'
        }), 500

@app.route('/api/logout', methods=['POST'])
def api_logout():
    """User logout API endpoint"""
    try:
        session.clear()
        return jsonify({
            'success': True,
            'message': 'Logged out successfully'
        })
    except Exception as e:
        print(f"Logout API error: {e}")
        return jsonify({
            'success': False,
            'message': 'Logout failed'
        }), 500

@app.route('/api/me')
def api_me():
    """Get current user information"""
    try:
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'message': 'Not logged in'
            }), 401

        return jsonify({
            'success': True,
            'user': {
                'user_id': session['user_id'],
                'username': session['username'],
                'user_type': session.get('user_type', 'customer')
            }
        })

    except Exception as e:
        print(f"Get user info error: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to get user information'
        }), 500

@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'message': 'Service is running'
    })

@app.route('/api/search')
def search_products():
    """Search products API endpoint"""
    try:
        query = request.args.get('q', '').strip()
        category = request.args.get('category', '').strip()
        limit = min(int(request.args.get('limit', 20)), 100)  # Max 100 results
        offset = int(request.args.get('offset', 0))

        if not query and not category:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Search query (q) or category is required'
            }), 400

        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row  # Enable dictionary-like access
        cursor = conn.cursor()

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

        if query:
            conditions.append("""
                (name LIKE ? OR description LIKE ? OR brand LIKE ? OR tags LIKE ?)
            """)
            search_term = f"%{query}%"
            params.extend([search_term, search_term, search_term, search_term])

        if category:
            conditions.append("category LIKE ?")
            params.append(f"%{category}%")

        if conditions:
            base_query += " AND " + " AND ".join(conditions)

        # Add sorting and pagination
        base_query += """
            ORDER BY
                CASE WHEN name LIKE ? THEN 1 ELSE 2 END,
                rating DESC,
                rating_count DESC
            LIMIT ? OFFSET ?
        """

        if query:
            params.insert(0, f"%{query}%")  # Add query for name match sorting

        params.extend([limit, offset])

        cursor.execute(base_query, params)
        products = cursor.fetchall()

        # Convert to list of dictionaries
        results = []
        for product in products:
            product_dict = dict(product)
            # Parse JSON fields if they exist
            if product_dict['tags']:
                try:
                    product_dict['tags'] = json.loads(product_dict['tags'])
                except:
                    product_dict['tags'] = []
            else:
                product_dict['tags'] = []

            # Add title field for frontend compatibility
            product_dict['title'] = product_dict['name']
            results.append(product_dict)

        # Get total count for pagination
        count_query = """
            SELECT COUNT(*) as total
            FROM products
            WHERE is_active = 1
        """
        if conditions:
            count_query += " AND " + " AND ".join(conditions)

        cursor.execute(count_query, params[:-2])  # Exclude limit and offset
        total_count = cursor.fetchone()['total']

        conn.close()

        return jsonify({
            'success': True,
            'query': query,
            'category': category,
            'results': results,
            'total_count': total_count,
            'limit': limit,
            'offset': offset,
            'has_more': offset + len(results) < total_count
        })

    except ValueError as e:
        return jsonify({
            'error': 'Bad Request',
            'message': 'Invalid parameters'
        }), 400
    except Exception as e:
        print(f"Search error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Search failed. Please try again later.'
        }), 500

@app.route('/api/natural-search', methods=['POST'])
def natural_search():
    """Natural language search API endpoint using AI"""
    try:
        data = request.get_json()

        if not data or 'query' not in data:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Query field is required'
            }), 400

        query = data['query'].strip()
        if not query:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Query cannot be empty'
            }), 400

        # Get natural search service instance
        search_service = get_natural_search_service()

        # Perform natural language search
        result = search_service.natural_search(query)

        if result['success']:
            # Format the response for frontend
            formatted_result = {
                'success': True,
                'query': result['query'],
                'entities': result.get('entities', {}),
                'search_strategy': result.get('search_strategy', ''),
                'key_factors': result.get('key_factors', []),
                'results': []
            }

            # Add ranked products to results
            for ranked_item in result.get('ranked_products', []):
                product = ranked_item['product']
                # Add title field for frontend compatibility
                product['title'] = product['name']

                formatted_result['results'].append({
                    'product': product,
                    'relevance_score': ranked_item.get('relevance_score', 0.0),
                    'reasoning': ranked_item.get('reasoning', '')
                })

            return jsonify(formatted_result)
        else:
            # Return error response
            return jsonify({
                'success': False,
                'error': result.get('error', 'search_failed'),
                'message': result.get('message', 'Natural search failed'),
                'entities': result.get('entities', {})
            }), result.get('status_code', 500)

    except Exception as e:
        print(f"Natural search API error: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal Server Error',
            'message': 'Natural search failed. Please try again later.'
        }), 500

@app.route('/api/image-search', methods=['POST'])
def image_search():
    """Image search API endpoint using AI"""
    try:
        print("=== Image search API called ===")
        data = request.get_json()
        print(f"Request data keys: {list(data.keys()) if data else 'No data'}")

        if not data or 'image_data' not in data:
            print("Error: No image_data field")
            return jsonify({
                'success': False,
                'error': 'Bad Request',
                'message': 'Image data field is required'
            }), 400

        image_data = data['image_data'].strip()
        print(f"Image data length: {len(image_data)}")
        print(f"Image data starts with: {image_data[:50]}...")

        if not image_data:
            print("Error: Empty image data")
            return jsonify({
                'success': False,
                'error': 'Bad Request',
                'message': 'Image data cannot be empty'
            }), 400

        # Validate base64 image data
        if not image_data.startswith('data:image/'):
            print("Error: Invalid image data format")
            return jsonify({
                'success': False,
                'error': 'Bad Request',
                'message': 'Invalid image data format'
            }), 400

        # Get image search service instance
        print("Getting image search service...")
        search_service = get_image_search_service()

        # Perform image search
        print("Starting image search...")
        result = search_service.image_search(image_data)
        print(f"Image search result success: {result.get('success')}")
        print(f"Image search result error: {result.get('error')}")

        if result['success']:
            # Format the response for frontend
            formatted_result = {
                'success': True,
                'results': result.get('results', []),
                'search_strategy': result.get('search_strategy', ''),
                'key_factors': result.get('key_factors', []),
                'image_features': result.get('image_features', {}),
                'ranking_criteria': result.get('ranking_criteria', [])
            }

            print("Returning successful response")
            return jsonify(formatted_result)
        else:
            # Return error response but include image features if available
            print(f"Image search failed: {result}")
            status_code = 200  # Return 200 even for no products found, let frontend handle it

            # Include image features in response so frontend can display them
            response_data = {
                'success': False,
                'error': result.get('error', 'search_failed'),
                'message': result.get('message', 'Image search failed'),
                'search_strategy': result.get('search_strategy', 'AI-powered visual search'),
                'key_factors': result.get('key_factors', []),
                'image_features': result.get('image_features', {}),
                'ranking_criteria': result.get('ranking_criteria', [])
            }

            return jsonify(response_data), status_code

    except Exception as e:
        print(f"=== Image search API EXCEPTION ===")
        print(f"Exception: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': 'Internal Server Error',
            'message': 'Image search failed. Please try again later.'
        }), 500

@app.route('/api/categories')
def get_categories():
    """Get all available categories"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("""
            SELECT category, COUNT(*) as product_count
            FROM products
            WHERE is_active = 1 AND category IS NOT NULL
            GROUP BY category
            ORDER BY product_count DESC
        """)

        categories = [{'name': row[0], 'count': row[1]} for row in cursor.fetchall()]
        conn.close()

        return jsonify({
            'success': True,
            'categories': categories
        })

    except Exception as e:
        print(f"Categories error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to fetch categories'
        }), 500

@app.route('/api/random-products')
def get_random_products():
    """Get random products for homepage display"""
    try:
        limit = min(int(request.args.get('limit', 8)), 20)  # Default 8, max 20

        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Get random products using ORDER BY RANDOM()
        cursor.execute("""
            SELECT id, name, description, price, category, subcategory,
                   brand, image_url, rating, rating_count, in_stock,
                   features, tags
            FROM products
            WHERE is_active = 1
            ORDER BY RANDOM()
            LIMIT ?
        """, (limit,))

        products = cursor.fetchall()

        # Convert to list of dictionaries
        results = []
        for product in products:
            product_dict = dict(product)
            # Parse JSON fields if they exist
            if product_dict['tags']:
                try:
                    product_dict['tags'] = json.loads(product_dict['tags'])
                except:
                    product_dict['tags'] = []
            else:
                product_dict['tags'] = []

            # Parse features if they exist
            if product_dict['features']:
                try:
                    product_dict['features'] = json.loads(product_dict['features'])
                except:
                    product_dict['features'] = []
            else:
                product_dict['features'] = []

            # Add title field for frontend compatibility
            product_dict['title'] = product_dict['name']
            results.append(product_dict)

        conn.close()

        return jsonify({
            'success': True,
            'products': results,
            'count': len(results)
        })

    except Exception as e:
        print(f"Random products error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to fetch random products'
        }), 500

@app.route('/product/<int:product_id>')
def product_details(product_id):
    """Product details page"""
    try:
        # Record browse history if user is logged in
        if 'user_id' in session:
            user_id = session['user_id']
            session_id = session.get('session_id', '')
            add_browse_history(user_id, product_id, session_id)

        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Get product by ID with owner information
        cursor.execute("""
            SELECT p.id, p.name, p.description, p.price, p.category, p.subcategory,
                   p.brand, p.image_url, p.rating, p.rating_count, p.in_stock,
                   p.features, p.tags, p.is_active, p.owner_id, p.stock,
                   u.username as owner_name, u.first_name as owner_first_name, u.email as owner_email
            FROM products p
            LEFT JOIN users u ON p.owner_id = u.id
            WHERE p.id = ? AND p.is_active = 1
        """, (product_id,))

        product = cursor.fetchone()

        if not product:
            conn.close()
            return render_template('product-details.html',
                                 error=f'Product with ID {product_id} not found.')

        # Convert to dictionary
        product_dict = dict(product)

        # Parse JSON fields if they exist
        if product_dict['tags']:
            try:
                product_dict['tags'] = json.loads(product_dict['tags'])
            except:
                product_dict['tags'] = []
        else:
            product_dict['tags'] = []

        # Parse features if they exist
        if product_dict['features']:
            try:
                product_dict['features'] = json.loads(product_dict['features'])
            except:
                product_dict['features'] = []
        else:
            product_dict['features'] = []

        # Add title field for frontend compatibility
        product_dict['title'] = product_dict['name']

        conn.close()

        return render_template('product-details.html', product=product_dict)

    except Exception as e:
        print(f"Product details error: {e}")
        return render_template('product-details.html',
                             error='Failed to load product details. Please try again later.')

@app.route('/api/product/<int:product_id>')
def get_product_details(product_id):
    """API endpoint to get product details"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Get product by ID with owner information
        cursor.execute("""
            SELECT p.id, p.name, p.description, p.price, p.category, p.subcategory,
                   p.brand, p.image_url, p.rating, p.rating_count, p.in_stock,
                   p.features, p.tags, p.is_active, p.owner_id, p.stock,
                   u.username as owner_name, u.first_name as owner_first_name, u.email as owner_email
            FROM products p
            LEFT JOIN users u ON p.owner_id = u.id
            WHERE p.id = ? AND p.is_active = 1
        """, (product_id,))

        product = cursor.fetchone()

        if not product:
            conn.close()
            return jsonify({
                'success': False,
                'error': 'Not Found',
                'message': f'Product with ID {product_id} not found'
            }), 404

        # Convert to dictionary
        product_dict = dict(product)

        # Parse JSON fields if they exist
        if product_dict['tags']:
            try:
                product_dict['tags'] = json.loads(product_dict['tags'])
            except:
                product_dict['tags'] = []
        else:
            product_dict['tags'] = []

        # Parse features if they exist
        if product_dict['features']:
            try:
                product_dict['features'] = json.loads(product_dict['features'])
            except:
                product_dict['features'] = []
        else:
            product_dict['features'] = []

        # Add title field for frontend compatibility
        product_dict['title'] = product_dict['name']

        conn.close()

        return jsonify({
            'success': True,
            'product': product_dict
        })

    except Exception as e:
        print(f"Product API error: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal Server Error',
            'message': 'Failed to fetch product details'
        }), 500

@app.route('/api/info')
def api_info():
    return jsonify({
        'version': '1.0.0',
        'name': 'Product Search API',
        'description': 'E-commerce product search API',
        'endpoints': {
            'search': '/api/search?q=query&category=cat',
            'natural_search': '/api/natural-search (POST)',
            'categories': '/api/categories',
            'llm': '/api/llm',
            'health': '/health'
        }
    })

@app.route('/api/product-qa', methods=['POST'])
def product_qa():
    """Product Q&A API endpoint using Gemini"""
    try:
        data = request.get_json()

        if not data or 'question' not in data or 'product' not in data:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Question and product fields are required'
            }), 400

        question = data['question'].strip()
        product = data['product']
        history = data.get('history', [])

        if not question:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Question cannot be empty'
            }), 400

        # Get LLM instance
        llm = get_llm_instance()

        # Create context-aware prompt
        context_prompt = create_product_qa_prompt(question, product, history)

        # Generate response using Gemini
        response = llm.generate_text(
            context_prompt,
            temperature=0.7,
            max_tokens=1024
        )

        if response:
            return jsonify({
                'success': True,
                'response': response,
                'question': question,
                'product_id': product.get('id')
            })
        else:
            return jsonify({
                'error': 'Internal Server Error',
                'message': 'Failed to generate response from AI'
            }), 500

    except Exception as e:
        print(f"Product Q&A API error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Product Q&A request failed. Please try again later.'
        }), 500

@app.route('/api/llm', methods=['POST'])
def llm_chat():
    """LLM chat API endpoint"""
    try:
        data = request.get_json()

        if not data or 'message' not in data:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Message field is required'
            }), 400

        message = data['message'].strip()
        if not message:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Message cannot be empty'
            }), 400

        # Get LLM instance and generate response
        llm = get_llm_instance()

        # Optional parameters
        temperature = data.get('temperature', 0.7)
        max_tokens = data.get('max_tokens', 1024)

        response = llm.generate_text(
            message,
            temperature=temperature,
            max_tokens=max_tokens
        )

        if response:
            return jsonify({
                'success': True,
                'response': response,
                'model_info': llm.get_model_info()
            })
        else:
            return jsonify({
                'error': 'Internal Server Error',
                'message': 'Failed to generate response from LLM'
            }), 500

    except Exception as e:
        print(f"LLM API error: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'LLM request failed. Please try again later.'
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Not Found',
        'message': 'The requested resource was not found'
    }), 404

# Survey functionality
def check_user_survey_status(user_id):
    """Check if user has completed the survey"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT has_completed_survey FROM user_survey_status WHERE user_id = ?", (user_id,))
        result = cursor.fetchone()
        conn.close()

        if result and result[0] == 1:
            return True
        return False
    except Exception as e:
        print(f"Error checking survey status: {e}")
        return False

def save_survey_response(user_id, question_type, responses):
    """Save survey response to database"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Convert responses list to JSON string
        responses_json = json.dumps(responses)

        # Insert or update response
        cursor.execute("""
            INSERT OR REPLACE INTO user_survey_responses
            (user_id, question_type, response_data, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, question_type, responses_json, get_sydney_datetime(), get_sydney_datetime()))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving survey response: {e}")
        return False

def mark_survey_completed(user_id):
    """Mark user as having completed the survey"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO user_survey_status
            (user_id, has_completed_survey, completion_date, updated_at)
            VALUES (?, 1, ?, ?)
        """, (user_id, get_sydney_datetime(), get_sydney_datetime()))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error marking survey completed: {e}")
        return False

def get_user_survey_data(user_id):
    """Get all survey responses for a user"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("""
            SELECT question_type, response_data
            FROM user_survey_responses
            WHERE user_id = ?
        """, (user_id,))

        responses = cursor.fetchall()
        conn.close()

        survey_data = {}
        for question_type, response_data in responses:
            try:
                survey_data[question_type] = json.loads(response_data)
            except:
                survey_data[question_type] = []

        return survey_data
    except Exception as e:
        print(f"Error getting survey data: {e}")
        return {}

def get_user_browse_history(user_id, limit=10):
    """Get user's recent browse history with product details"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT p.id, p.name, p.category, p.subcategory, p.brand,
                   p.price, p.description, p.tags, p.features,
                   bh.created_at as browse_date
            FROM user_browse_history bh
            JOIN products p ON bh.product_id = p.id
            WHERE bh.user_id = ? AND p.is_active = 1
            ORDER BY bh.created_at DESC
            LIMIT ?
        """, (user_id, limit))

        browse_history = []
        for row in cursor.fetchall():
            product = dict(row)
            # Parse JSON fields
            if product['tags']:
                try:
                    product['tags'] = json.loads(product['tags'])
                except:
                    product['tags'] = []
            else:
                product['tags'] = []

            if product['features']:
                try:
                    product['features'] = json.loads(product['features'])
                except:
                    product['features'] = []
            else:
                product['features'] = []

            browse_history.append(product)

        conn.close()
        return browse_history
    except Exception as e:
        print(f"Error getting browse history: {e}")
        return []

def get_user_purchase_history(user_id, limit=5):
    """Get user's recent purchase history with product details"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT p.id, p.name, p.category, p.subcategory, p.brand,
                   p.price, p.description, p.tags, p.features,
                   ph.quantity, ph.total_amount, ph.created_at as purchase_date
            FROM user_purchase_history ph
            JOIN products p ON ph.product_id = p.id
            WHERE ph.user_id = ? AND p.is_active = 1
            ORDER BY ph.created_at DESC
            LIMIT ?
        """, (user_id, limit))

        purchase_history = []
        for row in cursor.fetchall():
            product = dict(row)
            # Parse JSON fields
            if product['tags']:
                try:
                    product['tags'] = json.loads(product['tags'])
                except:
                    product['tags'] = []
            else:
                product['tags'] = []

            if product['features']:
                try:
                    product['features'] = json.loads(product['features'])
                except:
                    product['features'] = []
            else:
                product['features'] = []

            purchase_history.append(product)

        conn.close()
        return purchase_history
    except Exception as e:
        print(f"Error getting purchase history: {e}")
        return []

@app.route('/api/user-info', methods=['GET'])
def get_user_info():
    """Get current user information"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    return jsonify({
        'success': True,
        'user': {
            'id': session['user_id'],
            'username': session['username'],
            'user_type': session.get('user_type', 'customer')
        }
    })

@app.route('/api/survey/check', methods=['GET'])
def check_survey_status():
    """Check if current user needs to complete survey"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    user_id = session['user_id']
    has_completed = check_user_survey_status(user_id)

    return jsonify({
        'success': True,
        'needs_survey': not has_completed,
        'has_completed': has_completed
    })

@app.route('/api/survey/submit', methods=['POST'])
def submit_survey():
    """Submit survey responses"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    try:
        data = request.get_json()
        user_id = session['user_id']

        # Extract survey responses
        product_types = data.get('product_types', [])
        colors = data.get('colors', [])
        price_range = data.get('price_range', '')

        # Validate responses
        if not product_types or not colors or not price_range:
            return jsonify({
                'success': False,
                'error': 'All survey questions are required'
            }), 400

        # Save responses
        save_survey_response(user_id, 'product_types', product_types)
        save_survey_response(user_id, 'colors', colors)
        save_survey_response(user_id, 'price_range', [price_range])

        # Mark survey as completed
        mark_survey_completed(user_id)

        return jsonify({
            'success': True,
            'message': 'Survey completed successfully'
        })

    except Exception as e:
        print(f"Survey submission error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to submit survey'
        }), 500

@app.route('/survey')
def survey_page():
    """Show survey page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    if check_user_survey_status(user_id):
        return redirect(url_for('index'))

    return render_template('survey.html')

@app.route('/profile')
def profile_page():
    """Show user profile page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    return render_template('profile.html')

@app.route('/api/browse-history')
def get_browse_history():
    """Get user's browse history"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    user_id = session['user_id']

    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                ubh.product_id,
                p.name as product_name,
                p.price,
                p.category,
                p.image_url,
                ubh.created_at as viewed_at,
                ubh.view_duration_seconds
            FROM user_browse_history ubh
            JOIN products p ON ubh.product_id = p.id
            WHERE ubh.user_id = ?
            ORDER BY ubh.created_at DESC
            LIMIT 20
        """, (user_id,))

        results = cursor.fetchall()

        history = []
        for row in results:
            history.append({
                'product_id': row[0],
                'product_name': row[1],
                'price': row[2],
                'category': row[3],
                'image_url': row[4],
                'viewed_at': row[5],
                'view_duration_seconds': row[6]
            })

        conn.close()
        return jsonify({'success': True, 'history': history})

    except Exception as e:
        print(f"Error getting browse history: {e}")
        return jsonify({'success': False, 'error': 'Failed to get browse history'}), 500

@app.route('/api/purchase-history')
def get_purchase_history():
    """Get user's purchase history"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    user_id = session['user_id']

    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                uph.product_id,
                p.name as product_name,
                p.price,
                p.category,
                p.image_url,
                uph.quantity,
                uph.price_at_purchase,
                uph.created_at as purchased_at,
                uph.order_id
            FROM user_purchase_history uph
            JOIN products p ON uph.product_id = p.id
            WHERE uph.user_id = ?
            ORDER BY uph.created_at DESC
            LIMIT 20
        """, (user_id,))

        results = cursor.fetchall()

        history = []
        for row in results:
            # Use price_at_purchase if available, otherwise use current price
            price = row[6] if row[6] is not None else row[2]
            history.append({
                'product_id': row[0],
                'product_name': row[1],
                'price': price,
                'category': row[3],
                'image_url': row[4],
                'quantity': row[5],
                'purchased_at': row[7],
                'order_id': row[8]
            })

        conn.close()
        return jsonify({'success': True, 'history': history})

    except Exception as e:
        print(f"Error getting purchase history: {e}")
        return jsonify({'success': False, 'error': 'Failed to get purchase history'}), 500

# Browse history functionality
def add_browse_history(user_id, product_id, session_id=None):
    """Add a browse history record"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Check if last browse was the same product for this user
        cursor.execute("""
            SELECT product_id FROM user_browse_history
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT 1
        """, (user_id,))

        last_browsed = cursor.fetchone()

        # Only add if it's a different product
        if not last_browsed or last_browsed[0] != product_id:
            cursor.execute("""
                INSERT INTO user_browse_history
                (user_id, product_id, session_id, view_duration_seconds, is_favorite, created_at, updated_at)
                VALUES (?, ?, ?, 0, 0, ?, ?)
            """, (user_id, product_id, session_id or '', get_sydney_datetime(), get_sydney_datetime()))

            conn.commit()

        conn.close()
        return True
    except Exception as e:
        print(f"Error adding browse history: {e}")
        return False

@app.route('/api/browse/<int:product_id>', methods=['POST'])
def record_browse(product_id):
    """Record when a user views a product"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    user_id = session['user_id']
    session_id = session.get('session_id', '')

    if add_browse_history(user_id, product_id, session_id):
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'error': 'Failed to record browse'}), 500

# Purchase history functionality
def add_purchase_history(user_id, product_id, order_id, quantity=1, price_at_purchase=None):
    """Add a purchase history record"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Get current product price if not provided
        if price_at_purchase is None:
            cursor.execute("SELECT price FROM products WHERE id = ?", (product_id,))
            product_price = cursor.fetchone()
            if product_price:
                price_at_purchase = product_price[0]
            else:
                conn.close()
                return False

        total_amount = price_at_purchase * quantity

        cursor.execute("""
            INSERT INTO user_purchase_history
            (user_id, product_id, order_id, quantity, price_at_purchase, total_amount,
             currency, status, is_gift, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, 'USD', 'completed', 0, ?, ?)
        """, (user_id, product_id, order_id, quantity, price_at_purchase, total_amount,
              get_sydney_datetime(), get_sydney_datetime()))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error adding purchase history: {e}")
        return False

@app.route('/api/purchase/<int:product_id>', methods=['POST'])
def record_purchase(product_id):
    """Record when a user purchases a product"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    try:
        data = request.get_json()
        user_id = session['user_id']
        quantity = data.get('quantity', 1)

        # Generate a simple order ID
        order_id = f"ORD-{user_id}-{int(get_sydney_datetime().timestamp())}"

        if add_purchase_history(user_id, product_id, order_id, quantity):
            return jsonify({
                'success': True,
                'order_id': order_id,
                'message': 'Purchase recorded successfully'
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to record purchase'}), 500

    except Exception as e:
        print(f"Purchase recording error: {e}")
        return jsonify({'success': False, 'error': 'Failed to record purchase'}), 500

def analyze_user_preferences(user_id):
    """Analyze user preferences using AI based on their history and survey data"""
    try:
        # Get user data
        survey_data = get_user_survey_data(user_id)
        browse_history = get_user_browse_history(user_id, 10)
        purchase_history = get_user_purchase_history(user_id, 5)

        # Create prompt for AI analysis
        prompt = f"""You are an e-commerce recommendation AI assistant. Analyze the user data below and extract 5-10 keywords that represent this user's product preferences. These keywords will be used to find similar products in the database.

USER SURVEY RESPONSES:
- Product types interested in: {survey_data.get('product_types', [])}
- Preferred colors: {survey_data.get('colors', [])}
- Price range preference: {survey_data.get('price_range', [])}

RECENT BROWSE HISTORY (Last 10 products):
{json.dumps(browse_history, indent=2, default=str)}

RECENT PURCHASE HISTORY (Last 5 products):
{json.dumps(purchase_history, indent=2, default=str)}

ANALYSIS INSTRUCTIONS:
1. Look for patterns in categories, brands, product features, and price points
2. Consider both explicit preferences (survey) and implicit preferences (browsing/purchasing behavior)
3. Extract keywords that would be useful for finding similar products
4. Focus on specific attributes like product categories, brands, features, styles
5. Return ONLY a comma-separated list of 5-10 keywords
6. Keywords should be specific enough for product matching but general enough to find multiple products

Example response: "electronics, wireless, bluetooth, headphones, audio, portable"

User's preference keywords:"""

        # Get LLM instance and generate response
        llm = get_llm_instance()
        response = llm.generate_text(prompt, temperature=0.3, max_tokens=100)

        if response:
            # Clean and process the response
            keywords = [keyword.strip() for keyword in response.split(',')]
            # Filter out empty strings and limit to 10 keywords
            keywords = [kw for kw in keywords if kw][:10]
            return keywords
        else:
            # Fallback to basic survey preferences if AI fails
            fallback_keywords = []
            fallback_keywords.extend(survey_data.get('product_types', []))
            return fallback_keywords[:5]

    except Exception as e:
        print(f"Error analyzing user preferences: {e}")
        return []

def get_products_by_keywords(keywords, limit=10):
    """Get products that match the given keywords"""
    try:
        if not keywords:
            return []

        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Create search conditions for keywords
        search_conditions = []
        params = []

        for keyword in keywords:
            search_conditions.append("(LOWER(p.name) LIKE ? OR LOWER(p.description) LIKE ? OR LOWER(p.category) LIKE ? OR LOWER(p.brand) LIKE ? OR LOWER(p.tags) LIKE ?)")
            keyword_pattern = f"%{keyword.lower()}%"
            params.extend([keyword_pattern] * 5)

        # Build the query
        query = f"""
            SELECT DISTINCT p.id, p.name, p.description, p.price, p.category,
                   p.subcategory, p.brand, p.image_url, p.rating, p.rating_count,
                   p.tags, p.features, p.in_stock
            FROM products p
            WHERE p.is_active = 1 AND ({' OR '.join(search_conditions)})
            ORDER BY p.rating DESC, p.rating_count DESC
            LIMIT ?
        """
        params.append(limit)

        cursor.execute(query, params)
        products = []

        for row in cursor.fetchall():
            product = dict(row)
            # Parse JSON fields
            if product['tags']:
                try:
                    product['tags'] = json.loads(product['tags'])
                except:
                    product['tags'] = []
            else:
                product['tags'] = []

            if product['features']:
                try:
                    product['features'] = json.loads(product['features'])
                except:
                    product['features'] = []
            else:
                product['features'] = []

            products.append(product)

        conn.close()
        return products

    except Exception as e:
        print(f"Error getting products by keywords: {e}")
        return []

def rank_products_with_ai(user_id, products, keywords):
    """Use AI to rank products based on user preferences"""
    try:
        if not products:
            return []

        # Get user data for context
        survey_data = get_user_survey_data(user_id)
        browse_history = get_user_browse_history(user_id, 5)
        purchase_history = get_user_purchase_history(user_id, 3)

        # Create ranking prompt for AI
        ranking_prompt = f"""You are an e-commerce AI assistant. Please rank the following products based on how well they match this user's preferences.

USER PREFERENCES:
- Keywords: {', '.join(keywords)}
- Survey responses: {json.dumps(survey_data, indent=2)}
- Recent browse history: {json.dumps(browse_history, indent=2, default=str)}
- Recent purchase history: {json.dumps(purchase_history, indent=2, default=str)}

PRODUCTS TO RANK:
{json.dumps([{'id': p['id'], 'name': p['name'], 'category': p['category'], 'subcategory': p['subcategory'], 'brand': p['brand'], 'price': p['price'], 'tags': p['tags'], 'features': p['features'], 'rating': p['rating']} for p in products], indent=2)}

RANKING INSTRUCTIONS:
1. Consider the user's keywords, survey preferences, and browsing/purchase history
2. Rank products from 1 (best match) to {len(products)} (worst match)
3. For each product, provide a brief ranking reason (1-2 sentences)
4. Focus on relevance, quality, price-appropriateness, and user preference alignment
5. Return the response as JSON with the following format:
{{
  "ranked_products": [
    {{
      "id": product_id,
      "rank": 1,
      "reason": "Brief explanation of why this product ranks here"
    }},
    ...
  ]
}}

Example response:
{{
  "ranked_products": [
    {{
      "id": 123,
      "rank": 1,
      "reason": "Perfect match - Apple electronics with high rating, aligns with user's preference for premium smartphones"
    }},
    {{
      "id": 456,
      "rank": 2,
      "reason": "Good alternative - Similar category but different brand, still meets user's needs"
    }}
  ]
}}

Please rank these products:"""

        # Get AI ranking
        llm = get_llm_instance()
        ai_response = llm.generate_text(ranking_prompt, temperature=0.3, max_tokens=2000)

        if ai_response:
            try:
                # Clean up the response - remove markdown code blocks if present
                cleaned_response = ai_response.strip()
                if cleaned_response.startswith('```json'):
                    cleaned_response = cleaned_response[7:]  # Remove ```json
                if cleaned_response.endswith('```'):
                    cleaned_response = cleaned_response[:-3]  # Remove ```
                cleaned_response = cleaned_response.strip()

                # Parse the AI response
                ranking_data = json.loads(cleaned_response)
                ranked_products_data = ranking_data.get('ranked_products', [])

                # Create a mapping of product ID to ranking data
                ranking_map = {item['id']: {'rank': item['rank'], 'reason': item['reason']} for item in ranked_products_data}

                # Sort products based on ranking
                ranked_products = []
                for product in products:
                    product_id = product['id']
                    if product_id in ranking_map:
                        product['ai_rank'] = ranking_map[product_id]['rank']
                        product['ranking_reason'] = ranking_map[product_id]['reason']
                        ranked_products.append(product)
                    else:
                        # If no ranking found, put at the end
                        product['ai_rank'] = len(products) + 1
                        product['ranking_reason'] = 'No specific ranking available'
                        ranked_products.append(product)

                # Sort by rank
                ranked_products.sort(key=lambda x: x['ai_rank'])
                return ranked_products

            except json.JSONDecodeError as e:
                print(f"Error parsing AI ranking response: {e}")
                print(f"AI Response: {ai_response}")
                # Return original products if parsing fails
                return products
        else:
            print("AI ranking failed, returning original order")
            return products

    except Exception as e:
        print(f"Error in AI ranking: {e}")
        return products

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    """Get product recommendations based on user preferences"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    try:
        user_id = session['user_id']

        # Analyze user preferences to get keywords
        keywords = analyze_user_preferences(user_id)

        if not keywords:
            return jsonify({
                'success': True,
                'recommendations': [],
                'keywords': [],
                'message': 'Not enough data to generate recommendations'
            })

        # Get products based on keywords (get more for better ranking options)
        matched_products = get_products_by_keywords(keywords, 15)

        if not matched_products:
            return jsonify({
                'success': True,
                'recommendations': [],
                'keywords': keywords,
                'message': 'No products found matching your preferences'
            })

        # Use AI to rank the products
        ranked_products = rank_products_with_ai(user_id, matched_products, keywords)

        # Take top 10 ranked products
        recommendations = ranked_products[:10]

        return jsonify({
            'success': True,
            'recommendations': recommendations,
            'keywords': keywords,
            'message': f'Found and ranked {len(recommendations)} products based on your preferences'
        })

    except Exception as e:
        print(f"Recommendations error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to generate recommendations'
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Not Found',
        'message': 'The requested resource was not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'error': 'Internal Server Error',
        'message': 'An internal server error occurred'
    }), 500

# Admin Panel Routes
@app.route('/admin-panel')
def admin_panel():
    """Admin panel page for merchants"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if session.get('user_type') != 'merchant':
        return redirect(url_for('index'))

    return render_template('admin-panel.html')

@app.route('/api/merchant-products')
def get_merchant_products():
    """Get products uploaded by the current merchant"""
    if 'user_id' not in session or session.get('user_type') != 'merchant':
        return jsonify({
            'success': False,
            'error': 'Unauthorized'
        }), 401

    try:
        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, description, price, category, subcategory,
                   brand, image_url, rating, rating_count, in_stock,
                   features, tags, is_active, created_at
            FROM products
            ORDER BY created_at DESC
        """)

        products = cursor.fetchall()
        conn.close()

        product_list = []
        for product in products:
            product_dict = dict(product)
            # Parse JSON fields
            if product_dict['features']:
                try:
                    product_dict['features'] = json.loads(product_dict['features'])
                except:
                    product_dict['features'] = {}
            else:
                product_dict['features'] = {}

            if product_dict['tags']:
                try:
                    product_dict['tags'] = json.loads(product_dict['tags'])
                except:
                    product_dict['tags'] = []
            else:
                product_dict['tags'] = []

            product_list.append(product_dict)

        return jsonify({
            'success': True,
            'products': product_list
        })

    except Exception as e:
        print(f"Get merchant products error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to load products'
        }), 500

@app.route('/api/merchant/notifications')
def get_merchant_notifications():
    """Get merchant notifications including pending human agent requests"""
    if 'user_id' not in session or session.get('user_type') != 'merchant':
        return jsonify({
            'success': False,
            'error': 'Unauthorized'
        }), 401

    try:
        merchant_id = session['user_id']
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Get pending tickets that require human attention and haven't been notified
        cursor.execute("""
            SELECT COUNT(*) FROM customer_service_tickets
            WHERE merchant_id = ? AND requires_human_agent = 1 AND status = 'open' AND merchant_notified = 0
        """, (merchant_id,))
        pending_tickets = cursor.fetchone()[0]

        # Get recent unread messages (within 5 minutes)
        five_minutes_ago = get_sydney_datetime() - timedelta(minutes=5)
        cursor.execute("""
            SELECT COUNT(*) FROM chat_messages cm
            WHERE cm.receiver_id = ? AND cm.created_at >= ?
        """, (merchant_id, five_minutes_ago))
        recent_messages = cursor.fetchone()[0]

        # Get total unread count
        cursor.execute("""
            SELECT COUNT(*) FROM chat_messages cm
            WHERE cm.receiver_id = ? AND cm.created_at >= datetime('now', '-30 minutes')
        """, (merchant_id,))
        total_unread = cursor.fetchone()[0]

        conn.close()

        return jsonify({
            'success': True,
            'notifications': {
                'pending_tickets': pending_tickets,
                'recent_messages': recent_messages,
                'total_unread': total_unread,
                'has_notifications': pending_tickets > 0 or recent_messages > 0
            }
        })

    except Exception as e:
        print(f"Get merchant notifications error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to load notifications'
        }), 500

@app.route('/api/merchant/notifications/clear', methods=['POST'])
def clear_merchant_notifications():
    """Clear merchant notifications by marking tickets as notified"""
    if 'user_id' not in session or session.get('user_type') != 'merchant':
        return jsonify({
            'success': False,
            'error': 'Unauthorized'
        }), 401

    try:
        merchant_id = session['user_id']
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Mark pending tickets as notified
        cursor.execute("""
            UPDATE customer_service_tickets
            SET merchant_notified = 1, updated_at = CURRENT_TIMESTAMP
            WHERE merchant_id = ? AND requires_human_agent = 1 AND status = 'open' AND merchant_notified = 0
        """, (merchant_id,))

        affected_rows = cursor.rowcount
        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'cleared_count': affected_rows,
            'message': f'Notifications cleared for {affected_rows} tickets'
        })

    except Exception as e:
        print(f"Clear merchant notifications error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to clear notifications'
        }), 500

@app.route('/api/analyze-image', methods=['POST'])
def analyze_image():
    """Analyze product image using AI vision model"""
    if 'user_id' not in session or session.get('user_type') != 'merchant':
        return jsonify({
            'success': False,
            'error': 'Unauthorized'
        }), 401

    try:
        data = request.get_json()
        if not data or 'image_data' not in data:
            return jsonify({
                'success': False,
                'error': 'Image data is required'
            }), 400

        image_data = data['image_data']

        # Load the product analysis template
        template = _load_product_analysis_template()
        if not template:
            return jsonify({
                'success': False,
                'error': 'Failed to load analysis template'
            }), 500

        # Get LLM instance (same as image_search_service)
        llm = get_llm_instance()

        # Use the same image analysis logic as image_search_service
        print(f"Analyzing product image using LLM...")

        try:
            # Use LLM's analyze_image method
            response = llm.analyze_image(
                image_data,
                template,
                temperature=0.3,
                max_tokens=800
            )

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

                    return jsonify({
                        'success': True,
                        'features': features
                    })

                except json.JSONDecodeError as e:
                    print(f"JSON decode error: {e}")
                    print(f"Raw response: {response}")
                    # Parse manually if JSON parsing fails
                    features = parse_manual_features(response)
                    return jsonify({
                        'success': True,
                        'features': features
                    })
            else:
                print("No response from LLM")
                return jsonify({
                    'success': False,
                    'error': 'llm_failed',
                    'message': 'Failed to analyze image'
                }), 500

        except Exception as llm_error:
            print(f"LLM generation error: {llm_error}")
            import traceback
            traceback.print_exc()
            # Return fallback features instead of error (similar to image_search_service)
            fallback_features = {
                "material": "unknown material",
                "type": "unknown product",
                "features": "unknown features",
                "color": "unknown color",
                "style": "unknown style",
                "condition": "unknown"
            }
            return jsonify({
                'success': True,
                'features': fallback_features
            })

    except Exception as e:
        print(f"Image analysis error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': 'service_error',
            'message': 'Image analysis service encountered an error'
        }), 500


def _load_product_analysis_template() -> str:
    """Load the product analysis template"""
    try:
        template_path = 'templates/gemini/product_image_analysis.template'
        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error loading product analysis template: {e}")
        return ""

def parse_manual_features(text):
    """Parse features from text when JSON parsing fails"""
    # Simple keyword extraction as fallback
    features = {
        "material": "unknown material",
        "type": "unknown product",
        "features": "various features",
        "color": "unknown color",
        "style": "unknown style",
        "condition": "unknown condition"
    }

    text_lower = text.lower()

    # Material extraction
    materials = ["leather", "cotton", "plastic", "metal", "fabric", "wood", "rubber", "silicone", "glass"]
    for material in materials:
        if material in text_lower:
            features["material"] = material
            break

    # Type extraction
    types = ["wallet", "phone", "case", "dress", "shirt", "shoes", "bag", "electronics"]
    for ptype in types:
        if ptype in text_lower:
            features["type"] = ptype + ("" if not ptype.endswith("s") else "s")
            break

    # Color extraction
    colors = ["black", "white", "brown", "blue", "red", "green", "yellow", "pink", "gray"]
    for color in colors:
        if color in text_lower:
            features["color"] = color
            break

    return features

@app.route('/api/generate-seo-description', methods=['POST'])
def generate_seo_description():
    """Generate SEO-optimized product description"""
    if 'user_id' not in session or session.get('user_type') != 'merchant':
        return jsonify({
            'success': False,
            'error': 'Unauthorized'
        }), 401

    try:
        data = request.get_json()
        if not data or not all(k in data for k in ['name', 'price', 'features']):
            return jsonify({
                'success': False,
                'error': 'Product name, price, and features are required'
            }), 400

        product_name = data['name']
        price = data['price']
        features = data['features']

        # Get LLM instance
        llm = get_llm_instance()

        # Create prompt for SEO description generation
        description_prompt = f"""Generate a compelling, SEO-optimized product description for the following product:

Product Name: {product_name}
Price: ${price}
Features: {json.dumps(features, indent=2)}

Requirements:
1. Write 150-250 words that highlight key features and benefits
2. Include relevant keywords for search optimization
3. Focus on quality, craftsmanship, and value proposition
4. Use persuasive language that encourages purchase
5. Highlight unique selling points based on the features
6. Include practical use cases and benefits
7. Maintain a professional yet engaging tone

The description should be suitable for an e-commerce platform and help with both search rankings and conversion rates."""

        # Retry mechanism for description generation
        max_retries = 3
        description = None
        last_error = None

        for attempt in range(max_retries):
            try:
                print(f"Description generation attempt {attempt + 1}/{max_retries}")
                description = llm.generate_text(description_prompt, temperature=0.7, max_tokens=400)

                if description:
                    print(f"Description generated successfully on attempt {attempt + 1}")
                    break
                else:
                    print(f"No description received on attempt {attempt + 1}")

            except Exception as retry_error:
                last_error = retry_error
                print(f"Description generation attempt {attempt + 1} failed: {retry_error}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(1)  # Wait 1 second before retry

        if description:
            return jsonify({
                'success': True,
                'description': description.strip()
            })
        else:
            error_msg = 'Failed to generate description'
            if last_error:
                if 'SSL' in str(last_error) or 'connection' in str(last_error).lower():
                    error_msg = 'Network connection error. Please check your internet connection and try again.'
                elif 'timeout' in str(last_error).lower():
                    error_msg = 'Request timeout. Please try again.'
                else:
                    error_msg = f'LLM service error: {str(last_error)}'

            return jsonify({
                'success': False,
                'error': error_msg,
                'message': error_msg
            }), 500

    except Exception as e:
        print(f"Description generation error: {e}")
        error_msg = 'Failed to generate description'
        if 'SSL' in str(e) or 'connection' in str(e).lower():
            error_msg = 'Network connection error. Please check your internet connection and try again.'
        elif 'timeout' in str(e).lower():
            error_msg = 'Request timeout. Please try again.'

        return jsonify({
            'success': False,
            'error': error_msg,
            'message': error_msg
        }), 500

@app.route('/api/upload-product', methods=['POST'])
def upload_product():
    """Upload a new product"""
    if 'user_id' not in session or session.get('user_type') != 'merchant':
        return jsonify({
            'success': False,
            'error': 'Unauthorized'
        }), 401

    try:
        data = request.get_json()
        required_fields = ['name', 'price', 'category', 'description', 'features']

        if not data or not all(field in data for field in required_fields):
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400

        # Validate required fields
        if not data['name'].strip() or not data['category'].strip():
            return jsonify({
                'success': False,
                'error': 'Product name and category are required'
            }), 400

        # Generate unique SKU
        import uuid
        sku = f"SKU-{str(uuid.uuid4())[:8].upper()}"

        # Save image if provided
        image_url = None
        if data.get('image_data'):
            # For now, we'll save the image data URL
            # In a production environment, you would save to a file storage service
            image_url = data['image_data']

        # Parse features as JSON
        features_json = json.dumps(data['features']) if isinstance(data['features'], dict) else data['features']

        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO products (
                name, description, price, category, subcategory, brand, sku,
                image_url, features, tags, specifications, in_stock,
                stock_quantity, rating, rating_count, is_active, is_featured,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data['name'].strip(),
            data['description'].strip(),
            float(data['price']),
            data['category'].strip(),
            data.get('subcategory', ''),
            data.get('brand', ''),
            sku,
            image_url,
            features_json,
            json.dumps([]),  # tags as empty array
            json.dumps({}),  # specifications as empty object
            True,  # in_stock
            100,  # stock_quantity default
            0.0,  # rating default
            0,    # rating_count default
            True,  # is_active
            False, # is_featured
            get_sydney_datetime(),
            get_sydney_datetime()
        ))

        product_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': 'Product uploaded successfully',
            'product_id': product_id
        })

    except Exception as e:
        print(f"Product upload error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to upload product'
        }), 500

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """Delete a product"""
    if 'user_id' not in session or session.get('user_type') != 'merchant':
        return jsonify({
            'success': False,
            'error': 'Unauthorized'
        }), 401

    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Soft delete by setting is_active to False
        cursor.execute("""
            UPDATE products
            SET is_active = 0, updated_at = ?
            WHERE id = ?
        """, (get_sydney_datetime(), product_id))

        if cursor.rowcount == 0:
            conn.close()
            return jsonify({
                'success': False,
                'error': 'Product not found'
            }), 404

        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': 'Product deleted successfully'
        })

    except Exception as e:
        print(f"Product deletion error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to delete product'
        }), 500

# Complaint functionality
@app.route('/api/complaint', methods=['POST'])
def submit_complaint():
    """Submit a product complaint"""
    try:
        # Check if user is logged in
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'error': 'Not logged in'
            }), 401

        user_id = session['user_id']

        # Get request data
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'error': 'Invalid request data'
            }), 400

        product_id = data.get('product_id')
        complaint_text = data.get('complaint_text', '').strip()

        # Validate input
        if not product_id:
            return jsonify({
                'success': False,
                'error': 'Product ID is required'
            }), 400

        if not complaint_text:
            return jsonify({
                'success': False,
                'error': 'Complaint text is required'
            }), 400

        if len(complaint_text) > 1000:
            return jsonify({
                'success': False,
                'error': 'Complaint text is too long (max 1000 characters)'
            }), 400

        # Verify product exists and get merchant ID
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, owner_id FROM products WHERE id = ?", (product_id,))
        product = cursor.fetchone()

        if not product:
            conn.close()
            return jsonify({
                'success': False,
                'error': 'Product not found'
            }), 404

        merchant_id = product[1]  # owner_id is the merchant

        # Generate UUID for the complaint
        complaint_uuid = str(uuid.uuid4())

        # Insert complaint
        cursor.execute("""
            INSERT INTO complaints (user_id, product_id, merchant_id, complaint_text, status, created_at, updated_at, uuid, score)
            VALUES (?, ?, ?, ?, 'pending', ?, ?, ?, 0)
        """, (user_id, product_id, merchant_id, complaint_text, get_sydney_datetime(), get_sydney_datetime(), complaint_uuid))

        complaint_id = cursor.lastrowid
        conn.commit()
        conn.close()

        # Start AI scoring in a separate thread to avoid blocking the response
        scoring_thread = threading.Thread(
            target=score_complaint_async,
            args=(complaint_uuid, complaint_text)
        )
        scoring_thread.daemon = True  # Thread will exit when main program exits
        scoring_thread.start()

        return jsonify({
            'success': True,
            'message': 'Complaint submitted successfully and is being analyzed',
            'complaint_id': complaint_id,
            'complaint_uuid': complaint_uuid,
            'scoring_status': 'in_progress'
        })

    except Exception as e:
        print(f"Complaint submission error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to submit complaint. Please try again.'
        }), 500

@app.route('/api/complaints/unsolved', methods=['GET'])
def get_unsolved_complaints():
    """Get all unresolved complaints for the merchant"""
    try:
        # Check if user is logged in and is a merchant
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'error': 'Not logged in'
            }), 401

        user_id = session['user_id']

        # Verify user is merchant
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("SELECT user_type FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()

        if not user or user[0] != 'merchant':
            conn.close()
            return jsonify({
                'success': False,
                'error': 'Access denied. This page is only for merchants.'
            }), 403

        # Get unresolved complaints for this merchant
        cursor.execute("""
            SELECT c.id, c.uuid, c.complaint_text, c.score, c.status, c.created_at,
                   u.username as customer_name, p.name as product_name
            FROM complaints c
            JOIN users u ON c.user_id = u.id
            JOIN products p ON c.product_id = p.id
            WHERE c.merchant_id = ? AND c.status = 'pending'
            ORDER BY c.score DESC, c.created_at DESC
        """, (user_id,))

        complaints = cursor.fetchall()
        conn.close()

        # Format complaints data
        complaint_list = []
        for complaint in complaints:
            complaint_list.append({
                'id': complaint[0],
                'uuid': complaint[1],
                'complaint_text': complaint[2],
                'score': complaint[3],
                'status': complaint[4],
                'created_at': complaint[5],
                'customer_name': complaint[6],
                'product_name': complaint[7],
                'created_formatted': format_timestamp(complaint[5])
            })

        return jsonify({
            'success': True,
            'complaints': complaint_list,
            'total': len(complaint_list)
        })

    except Exception as e:
        print(f"Get complaints error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to fetch complaints. Please try again.'
        }), 500

@app.route('/api/complaints/<complaint_id>/solve', methods=['POST'])
def solve_complaint(complaint_id):
    """Mark a complaint as solved"""
    try:
        # Check if user is logged in and is a merchant
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'error': 'Not logged in'
            }), 401

        user_id = session['user_id']

        # Verify user is merchant
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("SELECT user_type FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()

        if not user or user[0] != 'merchant':
            conn.close()
            return jsonify({
                'success': False,
                'error': 'Access denied. This page is only for merchants.'
            }), 403

        # Update complaint status to solved
        cursor.execute("""
            UPDATE complaints
            SET status = 'solved', updated_at = ?
            WHERE uuid = ? AND merchant_id = ?
        """, (get_sydney_datetime(), complaint_id, user_id))

        if cursor.rowcount == 0:
            conn.close()
            return jsonify({
                'success': False,
                'error': 'Complaint not found or access denied.'
            }), 404

        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': 'Complaint marked as solved successfully'
        })

    except Exception as e:
        print(f"Solve complaint error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to mark complaint as solved. Please try again.'
        }), 500

def format_timestamp(timestamp_str):
    """Format timestamp for display"""
    try:
        if isinstance(timestamp_str, str):
            dt = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S.%f')
        else:
            dt = timestamp_str
        return dt.strftime('%Y-%m-%d %H:%M')
    except:
        return str(timestamp_str)

# Chat functionality
def get_or_create_conversation(user1_id, user2_id, product_id=None):
    """Get existing conversation or create new one"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Try to find existing conversation
        cursor.execute("""
            SELECT id FROM chat_conversations
            WHERE ((participant1_id = ? AND participant2_id = ?) OR
                   (participant1_id = ? AND participant2_id = ?))
            AND (product_id = ? OR product_id IS NULL)
            AND is_active = 1
            ORDER BY created_at DESC
            LIMIT 1
        """, (user1_id, user2_id, user2_id, user1_id, product_id))

        result = cursor.fetchone()

        if result:
            conversation_id = result[0]
        else:
            # Create new conversation
            cursor.execute("""
                INSERT INTO chat_conversations (participant1_id, participant2_id, product_id, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, (user1_id, user2_id, product_id, get_sydney_datetime(), get_sydney_datetime()))
            conversation_id = cursor.lastrowid

        conn.commit()
        conn.close()
        return conversation_id

    except Exception as e:
        print(f"Error getting/creating conversation: {e}")
        return None

def send_message(sender_id, receiver_id, message_text, product_id=None, is_first_message_after_page_load=False):
    """Send a chat message with intelligent customer service automation"""
    try:
        if not message_text.strip():
            return False, "Message cannot be empty"

        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        # Get or create conversation
        conversation_id = get_or_create_conversation(sender_id, receiver_id, product_id)
        if not conversation_id:
            conn.close()
            return False, "Failed to create conversation"

        # Insert the original message
        cursor.execute("""
            INSERT INTO chat_messages (sender_id, receiver_id, product_id, message_text, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (sender_id, receiver_id, product_id, message_text.strip(), get_sydney_datetime(), get_sydney_datetime()))

        message_id = cursor.lastrowid

        # Update conversation with last message info
        cursor.execute("""
            UPDATE chat_conversations
            SET last_message_id = ?, last_message_time = ?, updated_at = ?
            WHERE id = ?
        """, (message_id, get_sydney_datetime(), get_sydney_datetime(), conversation_id))

        # Commit the original message first to avoid database locking
        conn.commit()
        conn.close()

        print(f"✅ DEBUG: Original message {message_id} committed successfully")

        # Get the page load state for delivery detection
        page_load_state = is_first_message_after_page_load

        # Check if this is within 5 minutes (for legacy logic)
        is_within_5_minutes = page_load_state  # Simplified: if it's first message after page load, treat as within 5 minutes

        # Perform intelligent customer service automation for first messages within 5 minutes
        # This is done in a separate database connection to avoid locking
        try:
            print(f"🚀 DEBUG: Starting intelligent automation for message {message_id}")
            print(f"   First message after page load: {page_load_state}")
            print(f"   Sender: {sender_id}, Receiver: {receiver_id}")
            print(f"   Message: '{message_text}'")

            delivery_service = get_delivery_detection_service()
            analysis_result = delivery_service.should_analyze_for_delivery(
                sender_id, receiver_id, message_text, page_load_state, message_id
            )

            print(f"📊 DEBUG: Delivery analysis result: {analysis_result}")

            if analysis_result['should_analyze'] and analysis_result['delivery_analysis']:
                # Save delivery analysis result in separate connection
                automation_conn = sqlite3.connect('ecommerce.db')
                automation_cursor = automation_conn.cursor()

                delivery_data = analysis_result['delivery_analysis']
                automation_cursor.execute("""
                    INSERT INTO delivery_message_analysis
                    (message_id, sender_id, receiver_id, is_first_message_within_5_minutes, is_first_message_after_page_load,
                     is_delivery_issue, confidence, reasoning, analysis_method, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    message_id,
                    sender_id,
                    receiver_id,
                    is_within_5_minutes,  # is_first_message_within_5_minutes
                    page_load_state,  # is_first_message_after_page_load
                    delivery_data.get('is_delivery_issue'),
                    delivery_data.get('confidence'),
                    delivery_data.get('reasoning'),
                    delivery_data.get('method', 'ai_analysis'),
                    get_sydney_datetime()
                ))

                automation_conn.commit()
                automation_conn.close()

                print(f"✅ DEBUG: Delivery analysis completed for message {message_id}")
                print(f"   Is delivery issue: {delivery_data.get('is_delivery_issue')}")
                print(f"   Confidence: {delivery_data.get('confidence'):.2f}")

                # INTELLIGENT CUSTOMER SERVICE AUTOMATION
                logistics_service = get_logistics_service()

                if delivery_data.get('is_delivery_issue'):
                    # DELIVERY ISSUE - AUTOMATIC LOGISTICS RESPONSE
                    print(f"📦 DEBUG: Processing delivery inquiry for message {message_id}")

                    # Get customer's logistics information
                    logistics_data = logistics_service.get_customer_logistics(sender_id, receiver_id)

                    print(f"📋 DEBUG: Found {len(logistics_data)} logistics records")

                    if logistics_data:
                        # Generate automated response using AI
                        auto_response = logistics_service.generate_logistics_response(message_text, logistics_data)
                        print(f"🤖 DEBUG: Generated auto response: {auto_response[:100]}...")

                        # Create customer service ticket (skip if fails to avoid locking)
                        try:
                            ticket_id = logistics_service.create_customer_service_ticket(
                                conversation_id, sender_id, receiver_id,
                                'delivery_inquiry', requires_human=False, priority=1
                            )
                            print(f"🎫 DEBUG: Created service ticket {ticket_id}")
                        except Exception as e:
                            print(f"⚠️ DEBUG: Could not create service ticket (continuing): {e}")
                            ticket_id = None

                        # Send automated response using separate thread to avoid locking
                        import threading
                        import time

                        def delayed_automated_reply():
                            """Send automated reply after a short delay to avoid database locking"""
                            time.sleep(0.5)  # Wait 500ms for original transaction to complete
                            try:
                                response_success = logistics_service.send_automated_reply(
                                    receiver_id, sender_id, auto_response, conversation_id, product_id
                                )
                                if response_success:
                                    print(f"✅ DEBUG: Async automated reply sent successfully")

                                    # Update ticket status in separate connection
                                    try:
                                        ticket_conn = sqlite3.connect('ecommerce.db')
                                        ticket_cursor = ticket_conn.cursor()

                                        print(f"✅ DEBUG: Automatic logistics response sent for message {message_id}")
                                        # Mark ticket as auto_resolved
                                        ticket_cursor.execute("""
                                            UPDATE customer_service_tickets
                                            SET auto_reply_sent = TRUE, status = 'auto_resolved', resolved_at = ?
                                            WHERE id = ?
                                        """, (get_sydney_datetime(), ticket_id))
                                        ticket_conn.commit()
                                        ticket_conn.close()
                                        print(f"🎫 DEBUG: Service ticket {ticket_id} marked as auto_resolved")
                                    except Exception as ticket_error:
                                        print(f"⚠️ DEBUG: Could not update ticket status: {ticket_error}")
                                else:
                                    print(f"❌ DEBUG: Async automated reply failed")
                            except Exception as e:
                                print(f"❌ DEBUG: Error in async automated reply: {e}")

                        # Start automated reply in separate thread
                        reply_thread = threading.Thread(target=delayed_automated_reply, daemon=True)
                        reply_thread.start()
                        print(f"🔄 DEBUG: Started automated reply in background thread")
                    else:
                        print(f"⚠️ DEBUG: No logistics data found for customer {sender_id} from merchant {receiver_id}")

                        # Send automated response when no logistics data is found
                        no_data_response = "I couldn't find any delivery information for your account. If you're expecting a package, please check your order confirmation or provide your order number so I can help you better."
                        response_success = logistics_service.send_automated_reply(
                            receiver_id, sender_id, no_data_response, conversation_id, product_id
                        )

                        if response_success:
                            print(f"✅ DEBUG: No-delivery-data response sent for message {message_id}")
                        else:
                            print(f"❌ DEBUG: Failed to send no-delivery-data response")

                else:
                    # NON-DELIVERY ISSUE - MARK FOR HUMAN AGENT (don't send message here, let analyze-followup handle it)
                    print(f"👤 DEBUG: Non-delivery inquiry detected for message {message_id} - marking for human agent")

                    # Create urgent customer service ticket
                    ticket_id = logistics_service.create_customer_service_ticket(
                        conversation_id, sender_id, receiver_id,
                        'human_agent_required', requires_human=True, priority=2
                    )
                    print(f"🎫 DEBUG: Created urgent service ticket {ticket_id} - human agent connection will be handled by follow-up analysis")

                    # Update ticket status in separate connection
                    ticket_conn = sqlite3.connect('ecommerce.db')
                    ticket_cursor = ticket_conn.cursor()

                    # Mark as ready for human agent (follow-up analysis will send the connection message)
                    ticket_cursor.execute("""
                        UPDATE customer_service_tickets
                        SET status = 'pending_human_agent'
                        WHERE id = ?
                    """, (ticket_id,))

                    ticket_conn.commit()
                    ticket_conn.close()

                    print(f"🎫 DEBUG: Service ticket {ticket_id} marked for human agent - connection message will be sent by follow-up analysis")

            else:
                print(f"⏭️ DEBUG: Skipping delivery analysis (not within 5 minutes or no analysis)")
                # For regular messages that don't trigger automation, create merchant notification
                print(f"📢 DEBUG: Creating merchant notification for regular message {message_id}")
                try:
                    ticket_id = logistics_service.create_customer_service_ticket(
                        conversation_id, sender_id, receiver_id,
                        'new_message', requires_human=False, priority=0  # Lowest priority for regular messages
                    )
                    print(f"🔔 DEBUG: Created notification ticket {ticket_id} for merchant")
                except Exception as notify_error:
                    print(f"⚠️ DEBUG: Could not create merchant notification (continuing): {notify_error}")

        except Exception as automation_error:
            print(f"❌ DEBUG: Error in intelligent automation for message {message_id}: {automation_error}")
            import traceback
            traceback.print_exc()
            # Don't fail the message sending if automation fails
        return True, {"message_id": message_id, "conversation_id": conversation_id}

    except Exception as e:
        print(f"Error sending message: {e}")
        return False, "Failed to send message"

def get_conversation_messages(user_id, other_user_id, product_id=None, limit=50, after_time=None):
    """Get messages in a conversation, optionally after a specific time"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if after_time:
            # Convert ISO time to database format for proper comparison
            # Input: "2025-11-01T18:44:47.000Z" (UTC)
            # Output: "2025-11-02 05:44:47" (Sydney time, UTC+11)
            from datetime import datetime
            import pytz

            try:
                # Parse the ISO time (UTC)
                utc_time = datetime.fromisoformat(after_time.replace('Z', '+00:00'))
                # Convert to Sydney timezone
                sydney_tz = pytz.timezone('Australia/Sydney')
                sydney_time = utc_time.astimezone(sydney_tz)
                # Format to match database format: "2025-11-02 05:44:47"
                formatted_after_time = sydney_time.strftime('%Y-%m-%d %H:%M:%S')
                print(f"🔍 Time conversion: {after_time} (UTC) -> {formatted_after_time} (Sydney)")
            except Exception as e:
                print(f"Error converting time: {e}")
                formatted_after_time = after_time  # Fallback to original

            # Query for messages after a specific time (page load time)
            if product_id is not None:
                # Filter by specific product_id
                cursor.execute("""
                    SELECT cm.id, cm.sender_id, cm.receiver_id, cm.message_text,
                           cm.message_type, cm.is_read, cm.created_at,
                           u1.username as sender_name, u2.username as receiver_name
                    FROM chat_messages cm
                    JOIN users u1 ON cm.sender_id = u1.id
                    JOIN users u2 ON cm.receiver_id = u2.id
                    WHERE ((cm.sender_id = ? AND cm.receiver_id = ?) OR
                           (cm.sender_id = ? AND cm.receiver_id = ?))
                    AND (cm.product_id = ? OR cm.product_id IS NULL)
                    AND cm.created_at > ?
                    ORDER BY cm.created_at ASC
                    LIMIT ?
                """, (user_id, other_user_id, other_user_id, user_id, product_id, formatted_after_time, limit))
            else:
                # Get all messages regardless of product_id
                cursor.execute("""
                    SELECT cm.id, cm.sender_id, cm.receiver_id, cm.message_text,
                           cm.message_type, cm.is_read, cm.created_at,
                           u1.username as sender_name, u2.username as receiver_name
                    FROM chat_messages cm
                    JOIN users u1 ON cm.sender_id = u1.id
                    JOIN users u2 ON cm.receiver_id = u2.id
                    WHERE ((cm.sender_id = ? AND cm.receiver_id = ?) OR
                           (cm.sender_id = ? AND cm.receiver_id = ?))
                    AND cm.created_at > ?
                    ORDER BY cm.created_at ASC
                    LIMIT ?
                """, (user_id, other_user_id, other_user_id, user_id, formatted_after_time, limit))
        else:
            # Original query for all messages
            if product_id is not None:
                # Filter by specific product_id
                cursor.execute("""
                    SELECT cm.id, cm.sender_id, cm.receiver_id, cm.message_text,
                           cm.message_type, cm.is_read, cm.created_at,
                           u1.username as sender_name, u2.username as receiver_name
                    FROM chat_messages cm
                    JOIN users u1 ON cm.sender_id = u1.id
                    JOIN users u2 ON cm.receiver_id = u2.id
                    WHERE ((cm.sender_id = ? AND cm.receiver_id = ?) OR
                           (cm.sender_id = ? AND cm.receiver_id = ?))
                    AND (cm.product_id = ? OR cm.product_id IS NULL)
                    ORDER BY cm.created_at ASC
                    LIMIT ?
                """, (user_id, other_user_id, other_user_id, user_id, product_id, limit))
            else:
                # Get all messages regardless of product_id
                cursor.execute("""
                    SELECT cm.id, cm.sender_id, cm.receiver_id, cm.message_text,
                           cm.message_type, cm.is_read, cm.created_at,
                           u1.username as sender_name, u2.username as receiver_name
                    FROM chat_messages cm
                    JOIN users u1 ON cm.sender_id = u1.id
                    JOIN users u2 ON cm.receiver_id = u2.id
                    WHERE ((cm.sender_id = ? AND cm.receiver_id = ?) OR
                           (cm.sender_id = ? AND cm.receiver_id = ?))
                    ORDER BY cm.created_at ASC
                    LIMIT ?
                """, (user_id, other_user_id, other_user_id, user_id, limit))

        messages = []
        for row in cursor.fetchall():
            messages.append({
                'id': row['id'],
                'sender_id': row['sender_id'],
                'receiver_id': row['receiver_id'],
                'sender_name': row['sender_name'],
                'receiver_name': row['receiver_name'],
                'message_text': row['message_text'],
                'message_type': row['message_type'],
                'is_read': bool(row['is_read']),
                'created_at': row['created_at']
            })

        conn.close()
        return messages

    except Exception as e:
        print(f"Error getting conversation messages: {e}")
        return []

def get_user_conversations(user_id, limit=20):
    """Get all conversations for a user"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT DISTINCT
                cc.id as conversation_id,
                CASE
                    WHEN cc.participant1_id = ? THEN cc.participant2_id
                    ELSE cc.participant1_id
                END as other_user_id,
                u.username as other_user_name,
                p.name as product_name,
                p.id as product_id,
                cc.last_message_time,
                cm.message_text as last_message,
                cm.sender_id as last_message_sender
            FROM chat_conversations cc
            JOIN users u ON (CASE
                WHEN cc.participant1_id = ? THEN cc.participant2_id
                ELSE cc.participant1_id
            END) = u.id
            LEFT JOIN chat_messages cm ON cc.last_message_id = cm.id
            LEFT JOIN products p ON cc.product_id = p.id
            WHERE (cc.participant1_id = ? OR cc.participant2_id = ?)
            AND cc.is_active = 1
            ORDER BY cc.last_message_time DESC
            LIMIT ?
        """, (user_id, user_id, user_id, user_id, limit))

        conversations = []
        for row in cursor.fetchall():
            conversations.append({
                'conversation_id': row['conversation_id'],
                'other_user_id': row['other_user_id'],
                'other_user_name': row['other_user_name'],
                'product_name': row['product_name'],
                'product_id': row['product_id'],
                'last_message_time': row['last_message_time'],
                'last_message': row['last_message'],
                'last_message_sender': row['last_message_sender']
            })

        conn.close()
        return conversations

    except Exception as e:
        print(f"Error getting user conversations: {e}")
        return []

# Chat API endpoints
@app.route('/api/chat/send', methods=['POST'])
def api_send_message():
    """Send a chat message"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400

        receiver_id = data.get('receiver_id')
        message_text = data.get('message_text', '').strip()
        product_id = data.get('product_id')
        is_first_message_after_page_load = data.get('is_first_message_after_page_load', False)

        if not receiver_id:
            return jsonify({'success': False, 'error': 'Receiver ID is required'}), 400

        if not message_text:
            return jsonify({'success': False, 'error': 'Message text is required'}), 400

        sender_id = session['user_id']

        # Validate that receiver exists
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE id = ?", (receiver_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'success': False, 'error': 'Receiver not found'}), 404
        conn.close()

        # Send message
        success, result = send_message(sender_id, receiver_id, message_text, product_id, is_first_message_after_page_load)

        if success:
            return jsonify({
                'success': True,
                'message': 'Message sent successfully',
                'message_id': result['message_id'],
                'conversation_id': result['conversation_id']
            })
        else:
            return jsonify({'success': False, 'error': result}), 500

    except Exception as e:
        print(f"Send message API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to send message'}), 500

@app.route('/api/chat/conversations')
def api_get_conversations():
    """Get user's conversations"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    user_id = session['user_id']
    conversations = get_user_conversations(user_id)

    return jsonify({
        'success': True,
        'conversations': conversations
    })

@app.route('/api/chat/messages/<int:other_user_id>')
def api_get_messages(other_user_id):
    """Get messages with a specific user"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401

    try:
        user_id = session['user_id']
        product_id = request.args.get('product_id', type=int)
        after_time = request.args.get('after_time')  # New parameter to filter messages after page load

        messages = get_conversation_messages(user_id, other_user_id, product_id, after_time=after_time)

        return jsonify({
            'success': True,
            'messages': messages
        })

    except Exception as e:
        print(f"Get messages API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to get messages'}), 500

@app.route('/api/chat/product-owner/<int:product_id>')
def api_get_product_owner(product_id):
    """Get the owner of a product for chat"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("""
            SELECT owner_id, u.username, u.user_type
            FROM products p
            JOIN users u ON p.owner_id = u.id
            WHERE p.id = ? AND p.is_active = 1
        """, (product_id,))

        result = cursor.fetchone()
        conn.close()

        if not result:
            return jsonify({
                'success': False,
                'error': 'Product not found'
            }), 404

        owner_id, username, user_type = result

        return jsonify({
            'success': True,
            'owner_id': owner_id,
            'username': username,
            'user_type': user_type
        })

    except Exception as e:
        print(f"Get product owner API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to get product owner'}), 500

@app.route('/api/delivery-analysis')
def api_get_delivery_analysis():
    """Get delivery analysis results (for testing and monitoring)"""
    try:
        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT dma.*, cm.message_text, u1.username as sender_name, u2.username as receiver_name,
                   dma.created_at as analysis_time
            FROM delivery_message_analysis dma
            JOIN chat_messages cm ON dma.message_id = cm.id
            JOIN users u1 ON dma.sender_id = u1.id
            JOIN users u2 ON dma.receiver_id = u2.id
            ORDER BY dma.created_at DESC
            LIMIT 50
        """)

        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'message_id': row['message_id'],
                'message_text': row['message_text'],
                'sender_name': row['sender_name'],
                'receiver_name': row['receiver_name'],
                'is_first_message_after_page_load': bool(row['is_first_message_after_page_load']) if row['is_first_message_after_page_load'] is not None else False,
                'is_delivery_issue': bool(row['is_delivery_issue']) if row['is_delivery_issue'] is not None else None,
                'confidence': row['confidence'],
                'reasoning': row['reasoning'],
                'analysis_method': row['analysis_method'],
                'analysis_time': row['analysis_time']
            })

        conn.close()

        return jsonify({
            'success': True,
            'results': results,
            'total': len(results)
        })

    except Exception as e:
        print(f"Get delivery analysis API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to get delivery analysis'}), 500

@app.route('/api/customer-service-tickets')
def api_get_customer_service_tickets():
    """Get customer service tickets for merchants"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Not logged in'}), 401

        user_id = session['user_id']

        conn = sqlite3.connect('ecommerce.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT cst.*, u1.username as customer_name, cm.message_text as last_message,
                   cc.participant1_id, cc.participant2_id
            FROM customer_service_tickets cst
            JOIN users u1 ON cst.customer_id = u1.id
            JOIN chat_conversations cc ON cst.conversation_id = cc.id
            LEFT JOIN chat_messages cm ON cc.last_message_id = cm.id
            WHERE cst.merchant_id = ? AND cst.status != 'resolved'
            ORDER BY cst.created_at DESC
        """, (user_id,))

        tickets = []
        for row in cursor.fetchall():
            tickets.append({
                'id': row['id'],
                'conversation_id': row['conversation_id'],
                'customer_name': row['customer_name'],
                'ticket_type': row['ticket_type'],
                'status': row['status'],
                'priority': row['priority'],
                'requires_human_agent': bool(row['requires_human_agent']),
                'auto_reply_sent': bool(row['auto_reply_sent']),
                'merchant_notified': bool(row['merchant_notified']),
                'last_message': row['last_message'],
                'created_at': row['created_at']
            })

        conn.close()

        return jsonify({
            'success': True,
            'tickets': tickets,
            'total': len(tickets)
        })

    except Exception as e:
        print(f"Get customer service tickets API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to get tickets'}), 500

@app.route('/api/analyze-followup', methods=['POST'])
def api_analyze_followup():
    """Analyze customer follow-up message for emotion and urgency"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Not logged in'}), 401

        data = request.get_json()
        if not data or 'message_text' not in data or 'conversation_id' not in data:
            return jsonify({'success': False, 'error': 'Missing required data'}), 400

        message_text = data['message_text'].strip()
        conversation_id = data['conversation_id']
        user_id = session['user_id']

        # Get logistics service
        logistics_service = get_logistics_service()

        # Analyze customer emotion
        emotion_result = logistics_service.analyze_customer_emotion(message_text)

        response_data = {
            'success': True,
            'emotion_analysis': emotion_result,
            'requires_human_agent': emotion_result.get('requires_human_agent', False),
            'auto_response': None
        }

        # If requires human agent, create/update ticket and send auto response
        if emotion_result.get('requires_human_agent'):
            # Get conversation details
            conn = sqlite3.connect('ecommerce.db')
            cursor = conn.cursor()
            cursor.execute("""
                SELECT participant1_id, participant2_id FROM chat_conversations WHERE id = ?
            """, (conversation_id,))
            conv_result = cursor.fetchone()
            conn.close()

            if conv_result:
                # Determine which participant is the customer (not the current user)
                p1_id, p2_id = conv_result
                customer_id = p2_id if p1_id == user_id else p1_id

                # Create urgent ticket
                ticket_id = logistics_service.create_customer_service_ticket(
                    conversation_id, customer_id, user_id,
                    'urgent_followup', requires_human=True, priority=3
                )

                # Send auto response
                auto_response = "Connecting you with human agent now..."
                response_success = logistics_service.send_automated_reply(
                    user_id, customer_id, auto_response, conversation_id
                )

                if response_success:
                    response_data['auto_response'] = auto_response
                    print(f"✅ Urgent follow-up handled - human agent connected")

        return jsonify(response_data)

    except Exception as e:
        print(f"Analyze follow-up API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to analyze follow-up'}), 500

@app.route('/api/chat/conversation-id', methods=['POST'])
def api_get_conversation_id():
    """Get conversation ID for current chat"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Not logged in'}), 401

        data = request.get_json()
        if not data or 'receiver_id' not in data:
            return jsonify({'success': False, 'error': 'Missing receiver_id'}), 400

        user_id = session['user_id']
        receiver_id = data['receiver_id']
        product_id = data.get('product_id')

        # Get or create conversation
        conversation_id = get_or_create_conversation(user_id, receiver_id, product_id)
        if conversation_id:
            return jsonify({
                'success': True,
                'conversation_id': conversation_id
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to get conversation'}), 500

    except Exception as e:
        print(f"Get conversation ID API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to get conversation'}), 500

# Price Analysis APIs
@app.route('/api/price-analysis', methods=['POST'])
def run_price_analysis():
    """Run price analysis for tracked products"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Not logged in'}), 401

        user_id = session['user_id']

        # Check if user is admin
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT user_type FROM users WHERE id = ?", (user_id,))
        user_type = cursor.fetchone()
        conn.close()

        if not user_type or user_type[0] != 'admin':
            return jsonify({'success': False, 'error': 'Admin access required'}), 403

        # Run price analysis
        service = get_price_analysis_service()
        result = service.run_price_analysis()

        return jsonify(result)

    except Exception as e:
        print(f"Price analysis API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to run price analysis'}), 500


@app.route('/api/price-alerts', methods=['GET'])
def get_price_alerts():
    """Get pending price alerts"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Not logged in'}), 401

        user_id = session['user_id']

        # Check if user is admin
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT user_type FROM users WHERE id = ?", (user_id,))
        user_type = cursor.fetchone()
        conn.close()

        if not user_type or user_type[0] != 'admin':
            return jsonify({'success': False, 'error': 'Admin access required'}), 403

        # Get pending alerts
        service = get_price_analysis_service()
        alerts = service.get_pending_alerts()

        return jsonify({'success': True, 'alerts': alerts})

    except Exception as e:
        print(f"Get price alerts API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to get price alerts'}), 500


@app.route('/api/approve-price-change', methods=['POST'])
def approve_price_change():
    """Approve a price change"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Not logged in'}), 401

        user_id = session['user_id']

        # Check if user is admin
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT username, user_type FROM users WHERE id = ?", (user_id,))
        user_result = cursor.fetchone()
        conn.close()

        if not user_result or user_result[1] != 'admin':
            return jsonify({'success': False, 'error': 'Admin access required'}), 403

        username = user_result[0]
        data = request.get_json()
        alert_id = data.get('alert_id')

        if not alert_id:
            return jsonify({'success': False, 'error': 'Alert ID required'}), 400

        # Approve price change
        service = get_price_analysis_service()
        success = service.approve_price_change(alert_id, username)

        if success:
            return jsonify({'success': True, 'message': 'Price change approved and applied'})
        else:
            return jsonify({'success': False, 'error': 'Failed to approve price change'}), 500

    except Exception as e:
        print(f"Approve price change API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to approve price change'}), 500


@app.route('/api/price-history', methods=['GET'])
def get_price_history():
    """Get price change history"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Not logged in'}), 401

        user_id = session['user_id']

        # Check if user is admin
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT user_type FROM users WHERE id = ?", (user_id,))
        user_type = cursor.fetchone()

        if not user_type or user_type[0] != 'admin':
            return jsonify({'success': False, 'error': 'Admin access required'}), 403

        # Get price history
        cursor.execute("""
            SELECT product_name, old_price, new_price, change_percentage,
                   reason, changed_by, approved_by, created_at
            FROM price_change_history
            ORDER BY created_at DESC
            LIMIT 50
        """)

        history = []
        for row in cursor.fetchall():
            history.append({
                'product_name': row[0],
                'old_price': float(row[1]),
                'new_price': float(row[2]),
                'change_percentage': float(row[3]),
                'reason': row[4],
                'changed_by': row[5],
                'approved_by': row[6],
                'created_at': row[7]
            })

        conn.close()

        return jsonify({'success': True, 'history': history})

    except Exception as e:
        print(f"Get price history API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to get price history'}), 500


@app.route('/api/competitor-data', methods=['GET'])
def get_competitor_data():
    """Get competitor product data"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Not logged in'}), 401

        user_id = session['user_id']

        # Check if user is admin
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT user_type FROM users WHERE id = ?", (user_id,))
        user_type = cursor.fetchone()

        if not user_type or user_type[0] != 'admin':
            return jsonify({'success': False, 'error': 'Admin access required'}), 403

        # Get competitor data
        service = get_competitor_service()
        data = service.get_tracked_products_with_competitors()

        return jsonify({'success': True, 'data': data})

    except Exception as e:
        print(f"Get competitor data API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to get competitor data'}), 500


@app.route('/api/generate-random-price-data', methods=['POST'])
def generate_random_price_data():
    """Generate random competitor price data and create alerts"""
    try:
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Not logged in'}), 401

        user_id = session['user_id']

        # Check if user is admin
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT user_type FROM users WHERE id = ?", (user_id,))
        user_type = cursor.fetchone()

        if not user_type or user_type[0] != 'admin':
            return jsonify({'success': False, 'error': 'Admin access required'}), 403

        # Get tracked products
        cursor.execute("SELECT product_name FROM tracked_product WHERE is_active = 1")
        tracked_products = [row[0] for row in cursor.fetchall()]

        if not tracked_products:
            return jsonify({'success': False, 'error': 'No tracked products found'}), 400

        # Generate random competitor prices for tracked products
        import random

        competitors = ['Amazon', 'BestBuy', 'NewEgg', 'Target', 'Walmart', 'Costco', 'Sam\'s Club', 'BJ\'s']

        total_alerts_generated = 0
        products_updated = 0
        price_data_for_gemini = {}

        for product_name in tracked_products:
            # Get current product price
            cursor.execute("""
                SELECT price FROM products
                WHERE name = ? AND is_active = 1
                LIMIT 1
            """, (product_name,))

            product_result = cursor.fetchone()
            if not product_result:
                continue

            current_price = float(product_result[0])

            # Generate 3-6 random competitor prices
            num_competitors = random.randint(3, 6)
            selected_competitors = random.sample(competitors, num_competitors)

            competitor_prices = []
            for competitor in selected_competitors:
                # Generate price within ±30% of current price
                price_variation = random.uniform(-0.3, 0.3)
                competitor_price = current_price * (1 + price_variation)
                competitor_price = round(competitor_price, 2)

                competitor_prices.append(competitor_price)

                # Update or insert competitor data
                cursor.execute("""
                    INSERT OR REPLACE INTO competitor_product
                    (product_id, product_name, competitor_name, price, updated_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    cursor.execute("SELECT id FROM products WHERE name = ? LIMIT 1", (product_name,)).fetchone()[0],
                    product_name, competitor, competitor_price, get_sydney_datetime()
                ))

            # Store price data for Gemini analysis
            price_data_for_gemini[product_name] = {
                "our_prices": [current_price],
                "competitor_prices": competitor_prices
            }

        conn.commit()
        conn.close()

        # Use Gemini to analyze prices and generate intelligent recommendations
        gemini_alerts = 0
        if price_data_for_gemini:
            try:
                # Get price analysis service
                from price_analysis_service import get_price_analysis_service
                price_service = get_price_analysis_service()

                # Get Gemini recommendations
                gemini_recommendations = price_service.analyze_prices_with_gemini(price_data_for_gemini)

                # Create alerts based on Gemini recommendations
                conn = sqlite3.connect('ecommerce.db')
                cursor = conn.cursor()

                for product_name, percentage_change in gemini_recommendations.items():
                    # Get current price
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

                    # Only create alerts for significant changes (>10%)
                    if abs(percentage_change) >= 10:
                        alert_type = 'price_too_high' if percentage_change > 0 else 'price_too_low'

                        cursor.execute("""
                            INSERT OR REPLACE INTO price_alerts
                            (product_name, current_price, recommended_price, price_difference_percentage,
                             alert_type, status, gemini_analysis, created_at, updated_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            product_name, current_price, round(recommended_price, 2),
                            round(percentage_change, 2), alert_type, "pending",
                            json.dumps({
                                "recommendation": round(percentage_change, 2),
                                "analysis": f"Gemini AI analysis: {'Increase' if percentage_change > 0 else 'Decrease'} price by {abs(percentage_change):.1f}% for optimal market positioning"
                            }),
                            get_sydney_datetime(), get_sydney_datetime()
                        ))

                        gemini_alerts += 1
                        if product_name not in [alert.get('product_name') for alert in []]:  # Avoid double counting
                            products_updated += 1

                conn.commit()
                conn.close()

                print(f"Gemini generated {gemini_alerts} price alerts")

            except Exception as e:
                print(f"Error in Gemini analysis: {e}")

        total_alerts_generated += gemini_alerts

        return jsonify({
            'success': True,
            'message': f'Successfully generated random competitor prices with Gemini AI analysis',
            'products_updated': products_updated,
            'alerts_generated': total_alerts_generated,
            'gemini_alerts': gemini_alerts,
            'competitors_added': sum(random.randint(3, 6) for _ in tracked_products)
        })

    except Exception as e:
        print(f"Generate random price data API error: {e}")
        return jsonify({'success': False, 'error': 'Failed to generate random price data'}), 500


# Dashboard route
@app.route('/dashboard')
def dashboard():
    """Admin dashboard page"""
    try:
        if 'user_id' not in session:
            return redirect(url_for('login'))

        user_id = session['user_id']

        # Check if user is admin
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()
        cursor.execute("SELECT username, user_type FROM users WHERE id = ?", (user_id,))
        user_result = cursor.fetchone()
        conn.close()

        if not user_result or user_result[1] != 'admin':
            return redirect(url_for('index'))

        username = user_result[0]

        # Get pending alerts count for display
        service = get_price_analysis_service()
        alerts = service.get_pending_alerts()

        return render_template('dashboard.html',
                             username=username,
                             user_type='admin',
                             pending_alerts_count=len(alerts))

    except Exception as e:
        print(f"Dashboard error: {e}")
        return redirect(url_for('index'))

# Market Trends API Endpoints

@app.route('/api/market-trends/sales-analytics', methods=['GET'])
def get_sales_analytics():
    """Get sales analytics for the last 3 months"""
    try:
        service = get_market_trends_service()
        sales_data = service.get_sales_analytics()
        return jsonify({
            'success': True,
            'data': sales_data
        })
    except Exception as e:
        print(f"Error getting sales analytics: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/market-trends/external', methods=['GET'])
def get_external_market_trends():
    """Get external market trend indicators"""
    try:
        service = get_market_trends_service()
        trends_data = service.get_external_market_trends()
        return jsonify(trends_data)
    except Exception as e:
        print(f"Error getting external market trends: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/market-trends/demand-forecast', methods=['GET'])
def get_demand_forecast():
    """Generate demand forecast for next quarter"""
    try:
        service = get_market_trends_service()
        forecast_data = service.generate_demand_forecast()
        return jsonify(forecast_data)
    except Exception as e:
        print(f"Error generating demand forecast: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/market-trends/inventory-report', methods=['GET'])
def generate_inventory_report():
    """Generate inventory report based on demand forecast"""
    try:
        # Get demand forecast first
        service = get_market_trends_service()
        forecast_result = service.generate_demand_forecast()

        if not forecast_result.get('success'):
            return jsonify({
                'success': False,
                'error': 'Failed to generate demand forecast'
            }), 500

        forecast_data = forecast_result['forecast']

        # Get current inventory data
        conn = sqlite3.connect('ecommerce.db')
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                p.name,
                p.stock,
                p.price,
                COALESCE(SUM(sr.quantity), 0) as total_sold_last_3_months,
                p.category
            FROM products p
            LEFT JOIN sales_records sr ON p.name = sr.product_name
                AND sr.sale_date >= date('now', '-3 months')
            WHERE p.is_active = 1
            GROUP BY p.id, p.name, p.stock, p.price, p.category
            ORDER BY total_sold_last_3_months DESC
        """)

        current_inventory = cursor.fetchall()
        conn.close()

        # Generate inventory recommendations based on forecast
        product_forecasts = {item['product_name']: item for item in forecast_data.get('product_forecasts', [])}

        inventory_recommendations = []
        for product_name, stock, price, sold_3m, category in current_inventory:
            forecast = product_forecasts.get(product_name, {})
            demand_change = forecast.get('demand_change_percentage', 0)

            # Calculate recommended stock levels
            base_monthly_demand = sold_3m / 3  # Average monthly demand from last 3 months
            projected_monthly_demand = base_monthly_demand * (1 + demand_change / 100)
            quarterly_demand = projected_monthly_demand * 3

            # Calculate recommended stock (2 months of inventory + safety stock)
            recommended_stock = int(projected_monthly_demand * 2.5)
            min_stock = int(projected_monthly_demand * 0.5)  # Minimum safety stock

            # Generate action recommendation
            if stock < min_stock:
                action = "URGENT - Immediate restock required"
                priority = "High"
            elif stock < recommended_stock * 0.8:
                action = "Order soon - Stock below recommended level"
                priority = "Medium"
            elif stock > recommended_stock * 1.5:
                action = "Consider discount/promotion - Overstocked"
                priority = "Low"
            else:
                action = "Stock level optimal"
                priority = "Normal"

            inventory_recommendations.append({
                'product_name': product_name,
                'category': category,
                'current_stock': stock,
                'current_price': float(price),
                'sold_last_3_months': sold_3m,
                'demand_change_percentage': demand_change,
                'projected_quarterly_demand': int(quarterly_demand),
                'recommended_stock': recommended_stock,
                'min_stock': min_stock,
                'stock_gap': recommended_stock - stock,
                'action_required': action,
                'priority': priority,
                'confidence_level': forecast.get('confidence_level', 'medium')
            })

        # Sort by priority and stock gap
        priority_order = {'High': 1, 'Medium': 2, 'Normal': 3, 'Low': 4}
        inventory_recommendations.sort(key=lambda x: (priority_order.get(x['priority'], 5), -abs(x['stock_gap'])))

        return jsonify({
            'success': True,
            'report': {
                'generated_date': get_sydney_datetime().isoformat(),
                'quarter_forecasted': 'Q4 2025',
                'data_analysis_period': 'Last 3 Months',
                'economic_outlook': forecast_data.get('economic_outlook', {}),
                'strategic_recommendations': forecast_data.get('strategic_recommendations', []),
                'inventory_recommendations': inventory_recommendations,
                'summary': {
                    'total_products_analyzed': len(inventory_recommendations),
                    'urgent_restock_needed': len([r for r in inventory_recommendations if r['priority'] == 'High']),
                    'moderate_restock_needed': len([r for r in inventory_recommendations if r['priority'] == 'Medium']),
                    'overstocked_products': len([r for r in inventory_recommendations if r['priority'] == 'Low']),
                    'optimal_stock_products': len([r for r in inventory_recommendations if r['priority'] == 'Normal'])
                }
            }
        })

    except Exception as e:
        print(f"Error generating inventory report: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    # Initialize database timezone
    init_database_timezone()

    # Start price analysis scheduler
    start_price_analysis_scheduler()
    app.run(debug=True, host='0.0.0.0', port=8000)

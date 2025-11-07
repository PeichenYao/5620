# AI-Powered E-Commerce Platform

A comprehensive Flask-based e-commerce platform with AI-powered features including natural language search, image recognition, intelligent product recommendations, customer service chat, and advanced analytics dashboard.

## Project Overview

This AI-powered e-commerce platform represents a modern approach to online retail, integrating cutting-edge artificial intelligence technologies to enhance both customer experience and merchant operations. The platform goes beyond traditional e-commerce by incorporating:

- **Intelligent Search**: Natural language processing and computer vision enable customers to find products using conversational queries and images
- **AI-Powered Customer Service**: Automated Q&A, complaint scoring, and chat escalation reduce response times and improve satisfaction
- **Smart Analytics**: Real-time price monitoring, market trend analysis, and demand forecasting help merchants make data-driven decisions
- **Seamless Communication**: Integrated chat system with AI assistance connects customers with merchants efficiently

Built on a microservices-inspired architecture, the platform leverages multiple AI services including Google Gemini, OpenAI, and custom machine learning models to deliver a sophisticated shopping experience that adapts to user behavior and market conditions.

## Key Features

### Core E-Commerce Functionality
- **User Management**: Registration, login, profile management
- **Product Catalog**: Browse, search, and view product details
- **Shopping System**: Purchase history and browse tracking
- **Admin Panel**: Merchant dashboard for product management

### AI-Powered Features
- **Natural Language Search**: Intelligent product search using natural language queries
- **Visual Search**: Image-based product discovery and recognition
- **AI Q&A System**: Automated product question answering using Google Gemini
- **Smart Recommendations**: Personalized product suggestions based on user behavior
- **Complaint Scoring**: AI-powered priority scoring for customer complaints
- **Delivery Detection**: Automated package delivery analysis
- **Customer Service**: AI-assisted chat and ticket management

### Advanced Analytics
- **Price Analysis**: Automated price monitoring and competitor analysis
- **Market Trends**: Sales analytics and demand forecasting
- **Inventory Reports**: Stock management and alerts
- **Real-time Notifications**: Merchant alerts for various events

### Communication Features
- **Live Chat System**: Real-time messaging between customers and merchants
- **Chat Escalation**: Automatic escalation to human agents when needed
- **Support Tickets**: Structured customer service workflow

## Quick Start

### Prerequisites
- Python 3.9+
- uv (Python package manager)
- SQLite (included)

### Installation

#### Windows Installation

1. **Prerequisites for Windows**
   - Windows 10/11 (64-bit)
   - Python 3.9+ (Download from [python.org](https://www.python.org/downloads/))
   - Git for Windows (Download from [git-scm.com](https://git-scm.com/download/win))
   - PowerShell (included with Windows) or Command Prompt

2. **Install uv package manager on Windows**
   ```powershell
   # Using PowerShell (recommended)
   irm https://astral.sh/uv/install.ps1 | iex

   # OR using Command Prompt
   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

   Restart your terminal after installation.

3. **Clone the repository**
   ```powershell
   git clone <repository-url>
   cd aie
   ```

4. **Install dependencies using uv**
   ```powershell
   uv sync
   ```

5. **Set up environment variables**
   ```powershell
   copy .env.example .env
   # Edit .env with your configuration using Notepad or VS Code
   notepad .env
   ```

6. **Initialize the database**
   The database will be created automatically on first run as `ecommerce.db`

7. **Start the development server**
   ```powershell
   uv run python app.py
   ```

8. **Access the application**
   - Main application: http://localhost:8000
   - Admin panel: http://localhost:8000/admin-panel
   - Dashboard: http://localhost:8000/dashboard

#### Linux/macOS Installation

1. **Prerequisites**
   - Python 3.9+
   - uv (Python package manager)
   - SQLite (included)

2. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd aie
   ```

3. **Install dependencies using uv**
   ```bash
   uv sync
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize the database**
   The database will be created automatically on first run as `ecommerce.db`

6. **Start the development server**
   ```bash
   uv run python app.py
   ```

7. **Access the application**
   - Main application: http://localhost:8000
   - Admin panel: http://localhost:8000/admin-panel
   - Dashboard: http://localhost:8000/dashboard

## Project Structure

```
aie/
├── app.py                          # Main Flask application
├── config.py                       # Configuration settings
├── run.py                          # Application runner
├── pyproject.toml                  # Project dependencies
├── ecommerce.db                    # SQLite database
├── services/                       # AI and business logic services
│   ├── llm_module.py              # LLM integration
│   ├── natural_search_service.py  # Natural language search
│   ├── image_search_service.py    # Image recognition
│   ├── complaint_scorer.py        # Complaint scoring
│   ├── delivery_detection_service.py # Package detection
│   ├── logistics_service.py       # Logistics management
│   ├── price_analysis_service.py  # Price monitoring
│   ├── competitor_service.py      # Competitor analysis
│   └── market_trends_service.py   # Market analytics
├── templates/                      # HTML templates
│   ├── index.html                 # Main page
│   ├── admin-panel.html           # Merchant dashboard
│   ├── dashboard.html             # Analytics dashboard
│   ├── product-details.html       # Product page
│   └── ...
├── static/                         # Static assets (CSS, JS, images)
├── database/                       # Database schemas and migrations
├── docs/                          # Documentation
└── tests/                         # Test files
```

## Configuration

Create a `.env` file in the root directory:

```env
# Database
DATABASE_URL=sqlite:///ecommerce.db

# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_DEBUG=True
FLASK_HOST=0.0.0.0
FLASK_PORT=8000

# AI Services
GOOGLE_API_KEY=your-google-api-key
OPENAI_API_KEY=your-openai-api-key
LLM_MODEL=google/gemini-2.5-flash
LLM_BASE_URL=https://openrouter.ai/api

# Additional Configuration
UPLOAD_FOLDER=static/uploads
MAX_CONTENT_LENGTH=16777216
```

## API Endpoints

### User Management
- `POST /api/register` - User registration
- `POST /api/login` - User login
- `POST /api/logout` - User logout
- `GET /api/me` - Get current user info
- `GET /api/user-info` - Detailed user information

### Product Features
- `GET /api/categories` - Get product categories
- `GET /api/random-products` - Get random products
- `GET /api/product/<id>` - Get product details
- `POST /api/browse/<id>` - Track product browsing
- `POST /api/purchase/<id>` - Record product purchase

### AI-Powered Search
- `POST /api/natural-search` - Natural language product search
- `POST /api/image-search` - Image-based product search
- `POST /api/product-qa` - Product Q&A using AI
- `GET /api/recommendations` - Personalized recommendations

### Image & Content Analysis
- `POST /api/analyze-image` - Analyze uploaded images
- `POST /api/generate-seo-description` - Generate SEO descriptions
- `POST /api/upload-product` - Upload new products with images

### Customer Service
- `POST /api/complaint` - Submit customer complaints
- `GET /api/complaints/unsolved` - Get unsolved complaints
- `POST /api/complaints/<id>/solve` - Mark complaint as solved
- `POST /api/chat/send` - Send chat messages
- `GET /api/chat/conversations` - Get chat conversations

### Analytics & Monitoring
- `POST /api/price-analysis` - Analyze price trends
- `GET /api/price-alerts` - Get price alerts
- `GET /api/competitor-data` - Get competitor information
- `GET /api/market-trends/*` - Various market trend endpoints

## AI Features Usage

### Natural Language Search
Send natural language queries to find products:
```bash
curl -X POST http://localhost:8000/api/natural-search \
  -H "Content-Type: application/json" \
  -d '{"query": "show me red running shoes under $100"}'
```

### Image Search
Upload images to find similar products:
```bash
curl -X POST http://localhost:8000/api/image-search \
  -F "image=@product-image.jpg"
```

### Product Q&A
Ask questions about products:
```bash
curl -X POST http://localhost:8000/api/product-qa \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "question": "Is this machine washable?"}'
```

## Testing

Run individual test scripts:
```bash
# Test individual components
uv run python test_individual_components.py

# Test customer service scenarios
uv run python test_customer_service_scenarios.py

# Test delivery detection
uv run python test_delivery_detection.py

# Test AI image recognition
uv run python test_gemini_image.py
```

## Database Schema

The application uses SQLite with the following main tables:
- `users` - User accounts and profiles
- `products` - Product catalog
- `categories` - Product categories
- `purchases` - Purchase history
- `browse_history` - User browsing tracking
- `complaints` - Customer complaints
- `chat_messages` - Chat system messages
- `price_analysis` - Price monitoring data
- `notifications` - System notifications

## Security Features

- Password hashing with Werkzeug
- Session-based authentication
- SQL injection prevention with parameterized queries
- File upload security with type validation
- CSRF protection for form submissions

## Deployment

### Development

#### Windows Development
```powershell
# Run the application
uv run python app.py

# Alternative: Using Python directly
python app.py
```

#### Linux/macOS Development
```bash
uv run python app.py
```

## Monitoring & Analytics

The platform includes comprehensive monitoring:
- Real-time merchant notifications
- Sales analytics and reporting
- Price monitoring and alerts
- Customer service metrics
- User behavior tracking

## AI Integration

The platform integrates with multiple AI services:
- **Google Gemini**: Product Q&A and content generation
- **Computer Vision**: Image recognition and analysis
- **Natural Language Processing**: Search query understanding

## Advanced Technologies

### Artificial Intelligence & Machine Learning
- **Large Language Models (LLMs)**: Integration with state-of-the-art language models for natural language understanding and generation
- **Computer Vision**: Advanced image recognition and similarity matching for visual product discovery
- **Natural Language Processing (NLP)**: Sophisticated text analysis for search queries and customer interactions
- **Recommendation Algorithms**: Machine learning-based personalization using collaborative filtering and content-based recommendations
- **Sentiment Analysis**: Automated emotion detection in customer complaints and feedback

### Backend Architecture
- **Flask Framework**: Lightweight, modular Python web framework for rapid development
- **SQLite Database**: Reliable, file-based database with full-text search capabilities
- **RESTful API Design**: Clean, scalable API architecture following REST principles
- **Asynchronous Processing**: Background task processing for AI computations and data analysis
- **Microservices Pattern**: Modular service architecture for maintainability and scalability

### Frontend Technologies
- **Responsive Web Design**: Mobile-first design approach with Bootstrap and modern CSS
- **JavaScript ES6+**: Modern JavaScript features for dynamic user interfaces
- **Real-time Communication**: WebSocket-based chat system for instant messaging
- **Progressive Web App (PWA)**: Offline capabilities and app-like experience

### Data Processing & Analytics
- **Real-time Data Streaming**: Live updates for notifications and analytics
- **Time Series Analysis**: Advanced trend detection and forecasting algorithms
- **Price Optimization**: Automated pricing strategies based on competitor analysis
- **Behavioral Analytics**: User tracking and pattern recognition for insights


## Development Notes

- Uses `uv` for dependency management
- SQLite for data persistence (configurable to other databases)
- Modular service architecture for easy maintenance
- Comprehensive error handling and logging
- Responsive web design with modern UI/UX

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Windows Troubleshooting

### Common Windows Issues and Solutions

1. **PowerShell Execution Policy**
   ```powershell
   # If you get execution policy errors
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

2. **Python Not Found in PATH**
   ```powershell
   # Add Python to PATH permanently
   [Environment]::SetEnvironmentVariable("Path", $env:Path + ";C:\Python39\Scripts;C:\Python39", "User")
   # Restart PowerShell after running this command
   ```

3. **uv Installation Issues**
   ```powershell
   # If automatic installation fails, install manually
   Invoke-WebRequest -Uri "https://astral.sh/uv/x86_64-pc-windows-msvc/uv-installer.exe" -OutFile "uv-installer.exe"
   .\uv-installer.exe
   ```

4. **Port Already in Use**
   ```powershell
   # Find process using port 8000
   netstat -ano | findstr :8000
   # Kill the process (replace PID with actual process ID)
   taskkill /PID <PID> /F
   ```

5. **Database Permission Issues**
   ```powershell
   # Ensure write permissions for the database file
   icacls ecommerce.db /grant Users:(F)
   ```

6. **Virtual Environment Issues**
   ```powershell
   # Create virtual environment manually
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install uv
   uv sync
   ```

### Windows Performance Tips

- Use **Windows Terminal** for better performance and features
- Install **Windows Subsystem for Linux (WSL2)** for better Python performance
- Use **SSD storage** for better database performance
- Configure **Windows Defender** to exclude the project directory
- Use **PowerShell 7+** for better scripting capabilities

## Support

For support and questions:
- Check the documentation in the `docs/` folder
- Review the test files for usage examples
- Create an issue in the repository
- For Windows-specific issues, include your Windows version and PowerShell version in the issue

---

Built with using Flask, AI, and modern web technologies.

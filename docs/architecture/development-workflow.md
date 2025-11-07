# Development Workflow

Define the development setup and workflow for the fullstack application:

## Local Development Setup

### Prerequisites

```bash
# System requirements check
node --version  # >= 18.0.0
python --version  # >= 3.8
npm --version   # >= 8.0.0

# Install system dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install python3-dev python3-pip python3-venv

# Install system dependencies (macOS)
brew install python@3.8 node@18
```

### Initial Setup

```bash
# 1. Clone repository
git clone <repository-url>
cd ai-ecommerce

# 2. Run setup script
chmod +x scripts/setup.sh
./scripts/setup.sh

# 3. Setup environment variables
cp .env.example .env
# Edit .env file with actual API keys and configuration

# 4. Install frontend dependencies
npm install

# 5. Setup Python virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# or venv\Scripts\activate  # Windows

# 6. Install backend dependencies
pip install -r requirements.txt

# 7. Initialize database
python -c "
from api.shared.database import init_db
import asyncio
asyncio.run(init_db())
"

# 8. Start development services
./scripts/dev.sh
```

### Development Commands

```bash
# Start all services (frontend + 9 backend services)
npm run dev

# Start frontend only (Next.js dev server)
npm run dev:web
# Access: http://localhost:8000

# Start backend services only
./scripts/dev.sh
# Start: API Gateway (9000) + Services (9001-9009)

# Run tests
npm run test

# Code linting and formatting
npm run lint
npm run format

# Clean development environment
npm run clean
```

## Environment Configuration

### Required Environment Variables

```bash
# Frontend environment variables (.env.local)
NEXT_PUBLIC_API_URL=http://localhost:9000
NEXT_PUBLIC_APP_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development

# Backend environment variables (.env)
DATABASE_URL=sqlite:///./ecommerce.db

# LLM API configuration (OpenRouter)
LLM_BASE_URL=https://openrouter.ai/api
LLM_API_KEY=sk-or-v1-your-key-here
LLM_MODEL=google/gemini-2.5-flash

# JWT authentication
SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=24

# File upload
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760

# Logging configuration
LOG_LEVEL=INFO
LOG_FILE=./uploads/logs/app.log

# Service port configuration
API_GATEWAY_PORT=9000
SERVICE1_PORT=9001
SERVICE2_PORT=9002
SERVICE3_PORT=9003
SERVICE4_PORT=9004
SERVICE5_PORT=9005
SERVICE6_PORT=9006
SERVICE7_PORT=9007
SERVICE8_PORT=9008
SERVICE9_PORT=9009
```

## Development Scripts

### scripts/setup.sh
```bash
#!/bin/bash
set -e

echo "🚀 Setting up AI Ecommerce Platform development environment..."

# Check Node.js version
if ! command -v node &> /dev/null; then
    echo "❌ Please install Node.js (>= 18.0.0)"
    exit 1
fi

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Please install Python (>= 3.8)"
    exit 1
fi

# Create necessary directories
mkdir -p uploads/products
mkdir -p uploads/temp
mkdir -p uploads/logs

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
npm install

# Create Python virtual environment
echo "🐍 Setting up Python virtual environment..."
python3 -m venv venv

# Activate virtual environment and install backend dependencies
echo "📦 Installing backend dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Initialize database
echo "🗄️ Initializing database..."
python -c "
import asyncio
import sys
sys.path.append('api')
from shared.database import init_db
asyncio.run(init_db())
print('✅ Database initialized successfully')
"

# Create sample data
echo "📝 Creating sample data..."
python scripts/create_sample_data.py

echo "✅ Development environment setup complete!"
echo ""
echo "🎯 Next steps:"
echo "1. Edit .env file to configure API keys"
echo "2. Run 'npm run dev' to start development services"
echo "3. Visit http://localhost:8000 to view the application"
```

### scripts/dev.sh
```bash
#!/bin/bash
set -e

echo "🚀 Starting backend development services..."

# Activate Python virtual environment
source venv/bin/activate

# Set environment variables
export PYTHONPATH="${PYTHONPATH}:$(pwd)/api"

# Start API Gateway (background)
echo "🌐 Starting API Gateway on port 9000..."
cd api/gateway
python main.py &
GATEWAY_PID=$!
cd ../..

# Wait for Gateway to start
sleep 2

# Start microservices
echo "🔧 Starting microservices..."

for i in {1..9}; do
    echo "  Starting Service $i on port $((9000+i))..."
    cd api/service$i
    python main.py &
    eval "SERVICE${i}_PID=$!"
    cd ../..
    sleep 1
done

echo "✅ All backend services started!"
echo ""
echo "📊 Service status:"
echo "  API Gateway: http://localhost:9000"
echo "  Service 1: http://localhost:9001"
echo "  Service 2: http://localhost:9002"
echo "  ..."
echo "  Service 9: http://localhost:9009"
echo ""
echo "⏹️  Press Ctrl+C to stop all services"

# Wait for user interrupt
trap 'echo "🛑 Stopping all services..."; kill $GATEWAY_PID $SERVICE1_PID $SERVICE2_PID $SERVICE3_PID $SERVICE4_PID $SERVICE5_PID $SERVICE6_PID $SERVICE7_PID $SERVICE8_PID $SERVICE9_PID; exit' INT

wait
```

### scripts/create_sample_data.py
```python
#!/usr/bin/env python3
"""
Create sample data for development and testing
"""
import sys
import os
sys.path.append('api')

from sqlalchemy.orm import Session
from shared.database import SessionLocal, engine
from shared.models import User, Product, UserRole
import json
from datetime import datetime

def create_sample_data():
    db = SessionLocal()

    try:
        # Create sample users
        users = [
            User(
                email="consumer@example.com",
                password_hash="hashed_password",
                role=UserRole.CONSUMER,
                profile={"name": "Test Consumer", "phone": "123-456-7890"},
                preferences={"categories": ["electronics", "books"], "price_range": [10, 500]}
            ),
            User(
                email="merchant@example.com",
                password_hash="hashed_password",
                role=UserRole.MERCHANT,
                profile={"name": "Test Merchant", "phone": "098-765-4321"}
            ),
            User(
                email="admin@example.com",
                password_hash="hashed_password",
                role=UserRole.ADMIN,
                profile={"name": "Test Admin"}
            )
        ]

        for user in users:
            db.add(user)

        # Create sample products
        products = [
            Product(
                name="Waterproof Laptop Bag",
                description="Durable waterproof material, perfect fit for 15-inch laptops",
                price=29.99,
                category="electronics",
                image_url="/uploads/products/bag1.jpg",
                features="waterproof,15-inch,leather,zipper",
                specifications={"material": "leather", "color": "black", "warranty": "1 year"}
            ),
            Product(
                name="Smartphone Case",
                description="Clear protective case, drop and shock resistant",
                price=15.99,
                category="electronics",
                image_url="/uploads/products/phone1.jpg",
                features="transparent,shock-proof,scratch-resistant",
                specifications={"material": "TPU", "compatibility": "iPhone 13", "thickness": "0.3mm"}
            ),
            Product(
                name="Bluetooth Headphones",
                description="High-quality sound, noise cancellation feature",
                price=79.99,
                category="electronics",
                image_url="/uploads/products/headphone1.jpg",
                features="bluetooth,noise-cancelling,20h-battery",
                specifications={"battery": "20 hours", "connectivity": "Bluetooth 5.0", "weight": "250g"}
            )
        ]

        for product in products:
            db.add(product)

        db.commit()
        print("✅ Sample data created successfully")
        print(f"   Created {len(users)} users")
        print(f"   Created {len(products)} products")

    except Exception as e:
        print(f"❌ Failed to create sample data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()
```

---

**Detailed Development Workflow说明**:
- **Environment Isolation**: Use Python virtual environment and npm workspaces to ensure dependency isolation
- **Automated Setup**: Provide complete setup scripts to reduce manual configuration errors
- **Service Management**: Unified scripts to manage startup and shutdown of all services
- **Sample Data**: Automatically create test data for development and demonstration
- **Error Handling**: Comprehensive error handling and logging mechanisms
- **需要验证的假设**: Service startup order dependencies, port conflict handling, development environment performance impact

---

# Deployment Architecture

基于本地开发和云端部署的简化策略：

## Deployment Strategy

**Frontend Deployment:**
- **Platform**: 支持本地开发和云端部署
- **Build Command**: `npm run build`
- **Output Directory**: `.next`

**Backend Deployment:**
- **Platform**: 支持本地开发和云端无服务器部署
- **Build Command**: `pip install -r requirements.txt`
- **Deployment Method**: FastAPI应用，使用SQLite数据库

## Environment

| Environment | Frontend URL | Backend URL | Purpose |
|-------------|--------------|-------------|---------|
| Development | http://localhost:8000 | http://localhost:9000 | Local development |

## Local Production Setup

```bash
# scripts/local-production-setup.sh
#!/bin/bash
set -e

echo "🚀 Setting up local production environment..."

# Set production environment variables
export NODE_ENV=production
export ENVIRONMENT=production

# Build frontend for production
echo "🏗️ Building frontend for production..."
cd apps/web
npm run build
cd ../..

# Start backend services in production mode
echo "🚀 Starting backend services in production mode..."
./scripts/dev.sh

echo "✅ Local production environment ready!"
echo "Frontend: http://localhost:8000"
echo "Backend: http://localhost:9000"
```

## Database Setup

```python
# scripts/migrate.py
#!/usr/bin/env python3
"""
Database setup script for local development
"""
import sys
import os
sys.path.append('api')

from sqlalchemy import create_engine, text
from shared.database import Base

def setup_database():
    """Setup database for local development"""
    database_url = "sqlite:///./ecommerce.db"

    engine = create_engine(database_url)

    # Create all tables
    Base.metadata.create_all(engine)

    # Run specific optimizations
    with engine.connect() as conn:
        # Add indexes for performance
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_products_category ON products(category)"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_products_price ON products(price)"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_user_behaviors_user_id ON user_behaviors(user_id)"))

        conn.commit()

    print("✅ Database setup completed successfully")

if __name__ == "__main__":
    setup_database()
```

## Docker Support (可选)

```dockerfile
# Dockerfile (可选容器化部署)
FROM python:3.8-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 9000

# Start application
CMD ["python", "main.py"]
```

---

**最终简化部署架构说明**:
- **本地开发优先**: 专注于本地开发环境的搭建和使用
- **SQLite统一数据库**: 所有环境统一使用SQLite，简化数据库管理
- **直接启动方式**: 通过脚本直接启动所有服务，无需复杂的部署配置
- **基础构建支持**: 提供生产模式构建选项，满足基本的部署需求
- **需要验证的假设**: 本地环境的性能表现、SQLite的数据持久性、文件存储的可靠性。

这个简化的部署架构完全符合PRD的要求，专注于本地开发和无服务器部署的支持，同时保持了架构的简洁性和可维护性。

---

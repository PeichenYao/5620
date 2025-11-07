# Backend Architecture

基于FastAPI + Python 3.8+和微服务架构，定义后端特定的架构细节：

## Service Architecture

### Serverless Architecture

基于PRD的无服务器部署要求，采用FastAPI的轻量级部署模式：

#### Function Organization

```
services/
├── gateway/
│   ├── __init__.py
│   ├── main.py                 # FastAPI应用入口
│   ├── middleware/
│   │   ├── auth.py           # 认证中间件
│   │   ├── cors.py           # CORS中间件
│   │   └── logging.py        # 日志中间件
│   ├── routers/
│   │   ├── proxy.py          # 代理路由
│   │   └── health.py         # 健康检查
│   └── utils/
│       └── config.py         # 配置管理
├── service1/
│   ├── __init__.py
│   ├── main.py               # NLU服务入口
│   ├── routers/
│   │   └── search.py         # 搜索路由
│   ├── services/
│   │   ├── nlu_service.py    # NLU业务逻辑
│   │   └── gemini_client.py  # Gemini API客户端
│   ├── models/
│   │   └── schemas.py        # Pydantic模型
│   └── templates/
│       └── nlu_templates/    # NLU提示词模板
├── service2/
│   ├── __init__.py
│   ├── main.py               # 产品QA服务入口
│   ├── routers/
│   │   └── qa.py             # 问答路由
│   ├── services/
│   │   ├── qa_service.py     # QA业务逻辑
│   │   └── conversation.py   # 对话管理
│   └── models/
│       └── schemas.py        # Pydantic模型
└── shared/
    ├── __init__.py
    ├── database.py           # 数据库连接
    ├── models.py             # 数据模型
    ├── utils.py              # 工具函数
    └── exceptions.py         # 自定义异常
```

#### Function Template

```python
# services/service1/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .routers import search
from ..shared.database import init_db
from ..shared.middleware.logging import LoggingMiddleware
import uvicorn

app = FastAPI(
    title="NLU Service",
    description="自然语言理解服务",
    version="1.0.0"
)

# 中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(LoggingMiddleware, service_name="nlu-service")

# 路由注册
app.include_router(search.router, prefix="/api/v1/service1", tags=["NLU"])

@app.on_event("startup")
async def startup_event():
    await init_db()

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "nlu-service"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9001)
```

## Database Architecture

### Schema Design

```python
# shared/models.py
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class UserRole(enum.Enum):
    CONSUMER = "consumer"
    MERCHANT = "merchant"
    ADMIN = "admin"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    profile = Column(JSON)
    preferences = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)

    # 关系
    orders = relationship("Order", back_populates="user")
    behaviors = relationship("UserBehavior", back_populates="user")

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    price = Column(String(10, 2), nullable=False)
    category = Column(String(100), index=True, nullable=False)
    image_url = Column(String(500))
    features = Column(Text)  # 逗号分隔的特性
    specifications = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    reviews = relationship("ProductReview", back_populates="product")

# 其他数据模型...
```

### Data Access Layer

```python
# shared/database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from .models import Base
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ecommerce.db")

# 同步引擎（用于简单操作）
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 异步引擎（用于复杂操作）
async_engine = create_async_engine(DATABASE_URL.replace("sqlite://", "sqlite+aiosqlite://"))
AsyncSessionLocal = sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)

async def init_db():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_async_db():
    async with AsyncSessionLocal() as session:
        yield session
```

## Authentication and Authorization

### Auth Flow

```mermaid
sequenceDiagram
    participant U as 用户
    participant UI as 前端
    participant GW as API Gateway
    participant AUTH as Auth Service
    participant DB as SQLite

    U->>UI: 输入邮箱密码
    UI->>GW: POST /api/v1/auth/login
    GW->>AUTH: 转发登录请求

    AUTH->>DB: 验证用户凭据
    DB-->>AUTH: 返回用户信息

    AUTH->>AUTH: 生成JWT Token
    AUTH->>DB: 更新最后登录时间
    AUTH-->>GW: 返回Token和用户信息
    GW-->>UI: 返回认证结果
    UI-->>U: 登录成功

    Note over UI: 存储Token到localStorage

    UI->>GW: 带Token的API请求
    GW->>GW: 验证JWT Token
    GW-->>UI: 返回API响应
```

### Middleware/Guards

```python
# shared/middleware/auth.py
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from .database import get_db
from ..models import User
import os

security = HTTPBearer()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception

    return user

async def get_current_merchant(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.MERCHANT and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user

async def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user
```

---

**详细后端架构说明**:
- **微服务设计**: 每个服务独立运行，使用FastAPI的标准项目结构
- **数据库访问**: 统一的数据库连接池，支持同步和异步操作
- **认证授权**: 基于JWT的无状态认证，支持角色权限控制
- **错误处理**: 统一的异常处理和错误响应格式
- **日志记录**: 结构化日志记录，支持请求追踪和性能监控
- **需要验证的假设**: SQLite并发处理能力、JWT Token安全性、微服务间通信性能。

---

# Database Schema

基于概念数据模型，创建具体的SQLite数据库结构：

## Database Schema Design

```sql
-- 用户表
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) CHECK (role IN ('consumer', 'merchant', 'admin')) NOT NULL,
    profile JSON, -- {name: string, avatar?: string, phone?: string}
    preferences JSON, -- {categories: string[], price_range: [number, number]}
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME
);

-- 产品表
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    category VARCHAR(100) NOT NULL,
    image_url VARCHAR(500),
    features TEXT, -- 逗号分隔的特性，如 "waterproof,15-inch,leather"
    specifications JSON, -- 产品规格参数
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 订单表
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    status VARCHAR(20) CHECK (status IN ('pending', 'processing', 'shipped', 'delivered', 'cancelled')) DEFAULT 'pending',
    total_amount DECIMAL(10,2) NOT NULL,
    items JSON, -- [{product_id: number, quantity: number, price: number}]
    shipping_address JSON, -- {street: string, city: string, state: string, zip_code: string, country: string}
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    delivered_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 用户行为表
CREATE TABLE user_behaviors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    action_type VARCHAR(20) CHECK (action_type IN ('view', 'click', 'search', 'purchase', 'favorite')) NOT NULL,
    target_id INTEGER NOT NULL, -- 目标对象ID (产品ID等)
    metadata JSON, -- {search_query?: string, duration?: number, page?: string}
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 投诉表
CREATE TABLE complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    product_id INTEGER,
    order_id INTEGER,
    content TEXT NOT NULL,
    sentiment VARCHAR(20) CHECK (sentiment IN ('positive', 'neutral', 'negative', 'very_negative')),
    urgency VARCHAR(20) CHECK (urgency IN ('low', 'medium', 'high', 'critical')),
    category VARCHAR(30) CHECK (category IN ('delivery', 'product_quality', 'service', 'other')),
    status VARCHAR(20) CHECK (status IN ('pending', 'in_progress', 'resolved')) DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (product_id) REFERENCES products(id),
    FOREIGN KEY (order_id) REFERENCES orders(id)
);

-- 产品评论表
CREATE TABLE product_reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 搜索日志表
CREATE TABLE search_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    query TEXT NOT NULL,
    extracted_entities JSON, -- 提取的实体信息
    results_count INTEGER,
    response_time_ms INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- API调用日志表
CREATE TABLE api_call_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_name VARCHAR(50) NOT NULL,
    endpoint VARCHAR(200) NOT NULL,
    request_data JSON,
    response_data JSON,
    status_code INTEGER,
    response_time_ms INTEGER,
    error_message TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 推荐结果表
CREATE TABLE recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    product_ids JSON NOT NULL, -- [product_id1, product_id2, ...]
    recommendation_reasons JSON, -- [{product_id: number, reason: string}]
    algorithm_version VARCHAR(20),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 客服对话表
CREATE TABLE chat_conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    session_id VARCHAR(100) NOT NULL,
    messages JSON NOT NULL, -- [{role: 'user'|'bot', message: string, timestamp: string}]
    intent VARCHAR(50),
    escalation_needed BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 价格监控表
CREATE TABLE price_monitoring (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    competitor_prices JSON, -- [{competitor: string, price: number, recorded_at: string}]
    recommended_price DECIMAL(10,2),
    recommendation_reason TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- 需求预测表
CREATE TABLE demand_forecasts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    forecast_date DATE NOT NULL,
    predicted_quantity INTEGER,
    confidence_lower INTEGER,
    confidence_upper INTEGER,
    model_version VARCHAR(20),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- 创建索引优化查询性能
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_price ON products(price);
CREATE INDEX idx_products_features ON products(features);
CREATE INDEX idx_user_behaviors_user_id ON user_behaviors(user_id);
CREATE INDEX idx_user_behaviors_created_at ON user_behaviors(created_at);
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_complaints_user_id ON complaints(user_id);
CREATE INDEX idx_complaints_status ON complaints(status);
CREATE INDEX idx_search_logs_created_at ON search_logs(created_at);
CREATE INDEX idx_api_call_logs_service_name ON api_call_logs(service_name);
CREATE INDEX idx_recommendations_user_id ON recommendations(user_id);
```

---

**详细数据库设计说明**:
- **数据类型优化**: 使用适合的数据类型存储信息，JSON字段存储灵活的结构化数据
- **约束和验证**: 使用CHECK约束确保数据完整性，外键约束维护关系一致性
- **索引策略**: 为常用查询字段创建索引，优化查询性能
- **日志记录**: 完整的日志表支持系统监控和问题诊断
- **扩展性**: JSON字段的使用支持未来功能扩展而无需修改表结构
- **需要验证的假设**: JSON字段查询性能、索引对写操作的影响、数据库文件大小增长。

---

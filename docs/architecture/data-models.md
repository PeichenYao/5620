# Data Models

基于PRD需求定义的核心数据模型，这些模型将在前端和后端之间共享：

## Product (产品模型)

**Purpose**: 电商系统中的核心产品实体，包含所有产品相关信息

**Key Attributes**:
- id: integer - 产品唯一标识符
- name: string - 产品名称
- description: text - 产品详细描述
- price: decimal - 产品价格
- category: string - 产品类别
- image_url: string - 产品图片URL
- features: string - 产品特性，逗号分隔
- specifications: json - 产品规格参数
- created_at: datetime - 创建时间
- updated_at: datetime - 更新时间

### TypeScript Interface
```typescript
interface Product {
  id: number;
  name: string;
  description: string;
  price: number;
  category: string;
  image_url: string;
  features: string; // 逗号分隔的特性，如 "waterproof,15-inch,leather"
  specifications: Record<string, any>;
  created_at: string;
  updated_at: string;
}
```

### Relationships
- 一个产品可以有多个用户评论
- 一个产品可以出现在多个订单中
- 一个产品属于一个产品类别

**features字段使用示例**:
```
"waterproof,15-inch,leather,zipper,cushioned-strap"
"touchscreen,5.5-inch,128GB,dual-camera,5G"
"cotton,machine-washable,slim-fit,blue"
```

## User (用户模型)

**Purpose**: 系统用户实体，包含消费者、商家和管理员

**Key Attributes**:
- id: integer - 用户唯一标识符
- email: string - 用户邮箱
- password_hash: string - 密码哈希
- role: enum - 用户角色 (consumer/merchant/admin)
- profile: json - 用户档案信息
- preferences: json - 用户偏好设置
- created_at: datetime - 创建时间
- last_login: datetime - 最后登录时间

### TypeScript Interface
```typescript
interface User {
  id: number;
  email: string;
  role: 'consumer' | 'merchant' | 'admin';
  profile: {
    name: string;
    avatar?: string;
    phone?: string;
  };
  preferences: {
    categories: string[];
    price_range: [number, number];
  };
  created_at: string;
  last_login?: string;
}
```

### Relationships
- 一个用户可以有多个订单
- 一个用户可以有多个产品评论
- 一个用户可以有多个行为记录

## Order (订单模型)

**Purpose**: 用户购买订单实体，记录交易信息

**Key Attributes**:
- id: integer - 订单唯一标识符
- user_id: integer - 用户ID
- status: enum - 订单状态 (pending/processing/shipped/delivered/cancelled)
- total_amount: decimal - 订单总金额
- items: json - 订单商品列表
- shipping_address: json - 配送地址
- created_at: datetime - 创建时间
- delivered_at: datetime - 配送时间

### TypeScript Interface
```typescript
interface Order {
  id: number;
  user_id: number;
  status: 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled';
  total_amount: number;
  items: OrderItem[];
  shipping_address: {
    street: string;
    city: string;
    state: string;
    zip_code: string;
    country: string;
  };
  created_at: string;
  delivered_at?: string;
}

interface OrderItem {
  product_id: number;
  quantity: number;
  price: number;
}
```

### Relationships
- 一个订单属于一个用户
- 一个订单包含多个产品

## UserBehavior (用户行为模型)

**Purpose**: 记录用户行为数据，用于推荐系统分析

**Key Attributes**:
- id: integer - 行为记录ID
- user_id: integer - 用户ID
- action_type: enum - 行为类型 (view/click/search/purchase/favorite)
- target_id: integer - 目标对象ID (产品ID等)
- metadata: json - 行为元数据
- created_at: datetime - 行为时间

### TypeScript Interface
```typescript
interface UserBehavior {
  id: number;
  user_id: number;
  action_type: 'view' | 'click' | 'search' | 'purchase' | 'favorite';
  target_id: number;
  metadata: {
    search_query?: string;
    duration?: number;
    page?: string;
  };
  created_at: string;
}
```

### Relationships
- 一个行为记录属于一个用户
- 用于推荐系统分析和个性化

## Complaint (投诉模型)

**Purpose**: 客户投诉记录，用于客服和质量管理

**Key Attributes**:
- id: integer - 投诉ID
- user_id: integer - 用户ID
- product_id?: integer - 相关产品ID
- order_id?: integer - 相关订单ID
- content: text - 投诉内容
- sentiment: enum - 情感分类 (positive/neutral/negative/very_negative)
- urgency: enum - 紧急程度 (low/medium/high/critical)
- category: enum - 投诉类别 (delivery/product_quality/service/other)
- status: enum - 处理状态 (pending/in_progress/resolved)
- created_at: datetime - 创建时间

### TypeScript Interface
```typescript
interface Complaint {
  id: number;
  user_id: number;
  product_id?: number;
  order_id?: number;
  content: string;
  sentiment: 'positive' | 'neutral' | 'negative' | 'very_negative';
  urgency: 'low' | 'medium' | 'high' | 'critical';
  category: 'delivery' | 'product_quality' | 'service' | 'other';
  status: 'pending' | 'in_progress' | 'resolved';
  created_at: string;
}
```

### Relationships
- 一个投诉属于一个用户
- 一个投诉可能关联一个产品
- 一个投诉可能关联一个订单

---

**详细设计说明**:
- **数据类型选择**: 使用JSON字段存储灵活的结构化数据，如产品规格、用户偏好等，便于AI功能处理。
- **关系设计**: 简化关系设计，避免复杂的关联查询，符合SQLite的性能特点。
- **时间戳管理**: 统一使用ISO 8601格式的时间戳，便于前后端数据处理。
- **枚举类型**: 使用字符串枚举提高可读性，便于调试和维护。
- **TypeScript接口定义**: 提供类型安全的数据结构，确保前后端数据一致性。
- **需要验证的假设**: JSON字段查询性能、SQLite并发写入处理、数据迁移策略。

---

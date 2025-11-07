# AI Ecommerce Platform Fullstack Architecture Document

**Version**: v1.0
**Created Date**: 2025-10-27
**Author**: Architect Agent (Winston)
**Status**: Architecture Design Complete

---

## Introduction

这是一个智能零售和电商代理系统的全栈架构文档。该系统集成了Google Gemini 2.5 Flash AI模型，为消费者、商家和系统管理员提供AI增强的购物、管理和决策体验。

### Starter Template or Existing Project

**项目类型**: 绿地项目 (全新开发)

**技术基础**: 完全基于PRD定义的技术要求
- **前端**: Next.js 14 + TypeScript (简化使用) + Tailwind CSS
- **后端**: FastAPI + Python 3.8+
- **数据库**: SQLite (统一用于开发、测试和生产环境)
- **AI集成**: Google Gemini 2.5 Flash (1M token上下文窗口)
- **文件存储**: 本地文件系统 (支持最大10MB图片上传)

**部署策略 (严格遵循PRD)**:
- **开发环境**: 本地开发环境
- **生产环境**: 云端无服务器部署
- **数据库统一**: SQLite在所有环境 (简化部署，符合无服务器架构)

**架构特点**:
- 微服务架构 (9个独立功能服务)
- 单仓库 (Monorepo) 结构
- 结构化日志和请求追踪
- 指数退避重试机制 (2秒→3秒→5秒)

**关键简化决策**:
- 统一使用SQLite避免数据库迁移复杂性
- 本地文件存储简化文件管理
- 无服务器部署优先，避免容器化复杂性

---

## High Level Architecture

### Technical Summary

这是一个基于Google Gemini 2.5 Flash的智能电商全栈系统，采用微服务架构设计。前端使用Next.js提供响应式用户界面，后端由9个独立的FastAPI微服务组成，每个服务负责特定的AI功能。系统使用SQLite作为统一数据存储，支持本地开发和云端无服务器部署。整体架构强调模块化、可扩展性和快速原型开发，为消费者、商家和管理员提供AI增强的电商体验。

### Platform and Infrastructure Choice

**平台选择**: 基于PRD要求，选择无服务器优先的部署策略

**关键服务**:
- **前端托管**: Next.js优化平台
- **后端无服务器**: FastAPI支持的无服务器平台
- **数据库**: SQLite (所有环境统一)
- **AI服务**: OpenRouter中转的Google Gemini 2.5 Flash API
- **文件存储**: 本地文件系统

**部署区域**: 默认区域，优化全球访问速度

### Repository Structure

**结构**: Monorepo单仓库
**Monorepo工具**: npm workspaces + Python虚拟环境
**包组织**:
- `apps/web/` - Next.js前端应用 (端口: 8000)
- `services/gateway/` - API Gateway (端口: 9000)
- `services/service1/` - NLU服务 (端口: 9001)
- `services/service2/` - 产品QA服务 (端口: 9002)
- `services/service3/` - 视觉搜索服务 (端口: 9003)
- `services/service4/` - 推荐引擎 (端口: 9004)
- `services/service5/` - 内容生成服务 (端口: 9005)
- `services/service6/` - 投诉分析服务 (端口: 9006)
- `services/service7/` - 客服机器人 (端口: 9007)
- `services/service8/` - 价格智能服务 (端口: 9008)
- `services/service9/` - 需求预测服务 (端口: 9009)
- `packages/shared/` - 共享类型和工具
- `templates/gemini/` - Gemini API提示词模板

### High Level Architecture Diagram

```mermaid
graph TB
    subgraph "用户层"
        U1[消费者]
        U2[商家]
        U3[系统管理员]
    end

    subgraph "前端层"
        WEB[Next.js Web App<br/>端口: 8000]
    end

    subgraph "API Gateway<br/>FastAPI<br/>端口: 9000"
        GATEWAY[路由和认证<br/>统一入口]
    end

    subgraph "FastAPI微服务层"
        S1[Service 1: NLU<br/>FastAPI<br/>端口: 9001]
        S2[Service 2: 产品QA<br/>FastAPI<br/>端口: 9002]
        S3[Service 3: 视觉搜索<br/>FastAPI<br/>端口: 9003]
        S4[Service 4: 推荐引擎<br/>FastAPI<br/>端口: 9004]
        S5[Service 5: 内容生成<br/>FastAPI<br/>端口: 9005]
        S6[Service 6: 投诉分析<br/>FastAPI<br/>端口: 9006]
        S7[Service 7: 客服机器人<br/>FastAPI<br/>端口: 9007]
        S8[Service 8: 价格智能<br/>FastAPI<br/>端口: 9008]
        S9[Service 9: 需求预测<br/>FastAPI<br/>端口: 9009]
    end

    subgraph "数据层"
        DB[(SQLite Database<br/>统一数据库)]
        FILES[本地文件系统<br/>图片存储<br/>最大10MB]
    end

    subgraph "外部服务"
        GEMINI[OpenRouter: Gemini 2.5 Flash API<br/>1M token上下文]
    end

    U1 --> WEB
    U2 --> WEB
    U3 --> WEB
    WEB --> GATEWAY
    GATEWAY --> S1
    GATEWAY --> S2
    GATEWAY --> S3
    GATEWAY --> S4
    GATEWAY --> S5
    GATEWAY --> S6
    GATEWAY --> S7
    GATEWAY --> S8
    GATEWAY --> S9

    S1 --> DB
    S2 --> DB
    S3 --> DB
    S4 --> DB
    S5 --> DB
    S6 --> DB
    S7 --> DB
    S8 --> DB
    S9 --> DB

    S3 --> FILES
    S5 --> FILES

    S1 -.-> GEMINI
    S2 -.-> GEMINI
    S3 -.-> GEMINI
    S4 -.-> GEMINI
    S5 -.-> GEMINI
    S6 -.-> GEMINI
    S7 -.-> GEMINI
    S8 -.-> GEMINI
    S9 -.-> GEMINI
```

### Architectural Patterns

- **FastAPI微服务架构**: 9个独立的FastAPI应用，每个服务职责单一，独立部署
- **统一SQLite策略**: 所有服务共享一个SQLite数据库，简化部署和数据管理
- **API Gateway模式**: FastAPI实现的统一入口点，处理路由、认证和负载均衡
- **模板管理模式**: 标准化的Gemini API提示词模板系统，支持版本控制
- **错误处理模式**: 统一的指数退避重试机制 (2秒→3秒→5秒超时)
- **日志追踪模式**: 结构化日志，支持请求追踪和错误监控
- **Rationale**: 基于FastAPI的高性能和异步特性，结合SQLite的简单性，实现快速原型开发和部署。这种架构完全符合PRD的技术要求，同时保持了系统的可扩展性和维护性。

---

## Tech Stack

这是整个项目的确定技术选择，所有开发必须使用这些确切的版本和技术。本表格是技术决策的单一真实来源。

### Technology Stack Table

| Category | Technology | Version | Purpose | Rationale |
|----------|------------|---------|---------|-----------|
| **Frontend Language** | JavaScript | ES2022+ | 前端开发语言 | 现代JavaScript特性，简化开发，快速原型 |
| **Frontend Framework** | Next.js | 14.x | 全栈React框架 | 内置路由、API路由、SSR/SSG优化SEO |
| **UI Component Library** | Headless UI | 1.x | 无样式UI组件库 | 与Tailwind CSS完美集成，高度可定制 |
| **State Management** | Zustand | 4.x | 轻量级状态管理 | 简单易用，TypeScript友好，避免Redux复杂性 |
| **Backend Language** | Python | 3.8+ | 后端开发语言 | PRD要求，丰富的AI/ML生态系统 |
| **Backend Framework** | FastAPI | 0.104+ | 高性能Web框架 | 自动文档生成，异步支持，数据验证 |
| **API Style** | REST | - | API架构风格 | 简单成熟，易于理解和调试 |
| **Database** | SQLite | 3.x | 数据存储 | PRD要求，支持本地开发和无服务器部署 |
| **Cache** | Python内置缓存 | - | 缓存机制 | 简单有效，减少外部依赖 |
| **File Storage** | 本地文件系统 | - | 文件存储 | PRD要求，支持最大10MB图片上传 |
| **Authentication** | JWT | - | 身份认证 | 无状态认证，适合微服务架构 |
| **Frontend Testing** | Jest + React Testing Library | 最新版 | 前端测试 | React生态标准测试工具 |
| **Backend Testing** | pytest | 最新版 | 后端测试 | Python生态标准测试框架 |
| **E2E Testing** | Playwright | 最新版 | 端到端测试 | 现代浏览器自动化，多浏览器支持 |
| **Build Tool** | Next.js内置 | - | 前端构建工具 | Next.js内置优化，零配置构建 |
| **Bundler** | Webpack (Next.js内置) | - | 打包工具 | Next.js内置，无需额外配置 |
| **IaC Tool** | 无 | - | 基础设施即代码 | 简化部署，专注无服务器架构 |
| **CI/CD** | GitHub Actions | 最新版 | 持续集成部署 | 与GitHub深度集成，免费额度充足 |
| **Monitoring** | Python logging + 结构化日志 | - | 监控系统 | PRD要求，支持请求追踪和错误监控 |
| **Logging** | Python structlog | 最新版 | 日志记录 | 结构化日志，便于调试和分析 |
| **CSS Framework** | Tailwind CSS | 3.x | CSS框架 | 原子化CSS，快速开发，一致的设计系统 |

---

**详细技术决策说明**:
- **前端技术栈选择**: Next.js 14提供了完整的全栈解决方案，结合JavaScript的简单性和Tailwind CSS的高效开发速度。Zustand作为状态管理避免了Redux的复杂性，Headless UI提供了无样式的可定制组件。
- **后端技术栈选择**: 完全基于PRD要求，FastAPI提供了高性能异步处理和自动API文档生成，Python 3.8+确保了与AI库的兼容性。SQLite作为统一数据库简化了部署和开发流程。
- **测试策略**: Jest + React Testing Library用于前端组件测试，pytest用于后端API测试，Playwright用于端到端用户流程测试，形成完整的测试金字塔。
- **部署简化**: 避免复杂的IaC工具，专注于无服务器部署。GitHub Actions提供CI/CD自动化，减少手动部署错误。
- **需要验证的假设**: JavaScript开发的长期维护性、SQLite在高并发下的表现、无服务器部署的冷启动时间影响。

---

## Data Models

基于PRD需求定义的核心数据模型，这些模型将在前端和后端之间共享：

### Product (产品模型)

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

#### TypeScript Interface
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

#### Relationships
- 一个产品可以有多个用户评论
- 一个产品可以出现在多个订单中
- 一个产品属于一个产品类别

**features字段使用示例**:
```
"waterproof,15-inch,leather,zipper,cushioned-strap"
"touchscreen,5.5-inch,128GB,dual-camera,5G"
"cotton,machine-washable,slim-fit,blue"
```

### User (用户模型)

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

#### TypeScript Interface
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

#### Relationships
- 一个用户可以有多个订单
- 一个用户可以有多个产品评论
- 一个用户可以有多个行为记录

### Order (订单模型)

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

#### TypeScript Interface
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

#### Relationships
- 一个订单属于一个用户
- 一个订单包含多个产品

### UserBehavior (用户行为模型)

**Purpose**: 记录用户行为数据，用于推荐系统分析

**Key Attributes**:
- id: integer - 行为记录ID
- user_id: integer - 用户ID
- action_type: enum - 行为类型 (view/click/search/purchase/favorite)
- target_id: integer - 目标对象ID (产品ID等)
- metadata: json - 行为元数据
- created_at: datetime - 行为时间

#### TypeScript Interface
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

#### Relationships
- 一个行为记录属于一个用户
- 用于推荐系统分析和个性化

### Complaint (投诉模型)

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

#### TypeScript Interface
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

#### Relationships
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

## API Specification

基于选择的REST API风格，定义完整的API规范，涵盖所有微服务的端点：

### REST API Specification

```yaml
openapi: 3.0.0
info:
  title: AI Ecommerce Platform API
  version: 1.0.0
  description: 基于Gemini 2.5 Flash的智能电商平台API
servers:
  - url: http://localhost:9000
    description: 本地开发环境API Gateway
  - url: https://api.example.com
    description: 生产环境API Gateway

paths:
  # Service 1: NLU自然语言理解服务
  /api/v1/service1/search:
    post:
      summary: 自然语言产品搜索
      tags: [NLU Service]
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                query:
                  type: string
                  example: "waterproof 15-inch laptop bag under $50"
                user_id:
                  type: integer
                  example: 123
      responses:
        '200':
          description: 搜索成功
          content:
            application/json:
              schema:
                type: object
                properties:
                  results:
                    type: array
                    items:
                      $ref: '#/components/schemas/Product'
                  explanations:
                    type: array
                    items:
                      type: string

  # Service 2: 产品问答服务
  /api/v1/service2/products/{product_id}/qa:
    post:
      summary: 产品问答
      tags: [Product QA Service]
      parameters:
        - name: product_id
          in: path
          required: true
          schema:
            type: integer
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                question:
                  type: string
                  example: "Is this bag waterproof?"
                user_id:
                  type: integer
                  example: 123
      responses:
        '200':
          description: 问答成功
          content:
            application/json:
              schema:
                type: object
                properties:
                  answer:
                    type: string
                  sources:
                    type: array
                    items:
                      type: string

  # Service 3: 视觉搜索服务
  /api/v1/service3/visual-search:
    post:
      summary: 视觉产品搜索
      tags: [Visual Search Service]
      requestBody:
        required: true
        content:
          multipart/form-data:
            schema:
              type: object
              properties:
                image:
                  type: string
                  format: binary
                  description: 产品图片文件
                user_id:
                  type: integer
                  example: 123
      responses:
        '200':
          description: 视觉搜索成功
          content:
            application/json:
              schema:
                type: object
                properties:
                  results:
                    type: array
                    items:
                      type: object
                      properties:
                        product:
                          $ref: '#/components/schemas/Product'
                        similarity_score:
                          type: number

  # Service 4: 推荐引擎
  /api/v1/service4/recommendations:
    get:
      summary: 获取个性化推荐
      tags: [Recommendation Service]
      parameters:
        - name: user_id
          in: query
          required: true
          schema:
            type: integer
        - name: limit
          in: query
          schema:
            type: integer
            default: 5
      responses:
        '200':
          description: 推荐成功
          content:
            application/json:
              schema:
                type: object
                properties:
                  recommendations:
                    type: array
                    items:
                      type: object
                      properties:
                        product:
                          $ref: '#/components/schemas/Product'
                        reason:
                          type: string

  # Service 5: 内容生成服务
  /api/v1/service5/generate-description:
    post:
      summary: 生成产品描述
      tags: [Content Generation Service]
      requestBody:
        required: true
        content:
          multipart/form-data:
            schema:
              type: object
              properties:
                product_name:
                  type: string
                product_price:
                  type: number
                image:
                  type: string
                  format: binary
                  description: 产品图片文件
      responses:
        '200':
          description: 描述生成成功
          content:
            application/json:
              schema:
                type: object
                properties:
                  description:
                    type: string
                  seo_keywords:
                    type: array
                    items:
                      type: string

  # Service 6: 投诉分析服务
  /api/v1/service6/complaints/analyze:
    post:
      summary: 分析投诉优先级
      tags: [Complaint Analysis Service]
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                complaint_text:
                  type: string
                customer_info:
                  type: object
                product_info:
                  type: object
      responses:
        '200':
          description: 分析成功
          content:
            application/json:
              schema:
                type: object
                properties:
                  sentiment:
                    type: string
                    enum: [positive, neutral, negative, very_negative]
                  urgency:
                    type: string
                    enum: [low, medium, high, critical]
                  category:
                    type: string
                    enum: [delivery, product_quality, service, other]
                  priority_score:
                    type: number

  # Service 7: 客服机器人
  /api/v1/service7/customer-service/chat:
    post:
      summary: 客服对话
      tags: [Customer Service Bot]
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                message:
                  type: string
                user_id:
                  type: integer
                conversation_history:
                  type: array
                  items:
                    type: object
                    properties:
                      role:
                        type: string
                        enum: [user, bot]
                      message:
                        type: string
      responses:
        '200':
          description: 对话响应
          content:
            application/json:
              schema:
                type: object
                properties:
                  response:
                    type: string
                  intent:
                    type: string
                  escalation_needed:
                    type: boolean

  # Service 8: 价格智能服务
  /api/v1/service8/price-analysis:
    get:
      summary: 获取价格分析建议
      tags: [Price Intelligence Service]
      parameters:
        - name: product_id
          in: query
          required: true
          schema:
            type: integer
      responses:
        '200':
          description: 价格分析成功
          content:
            application/json:
              schema:
                type: object
                properties:
                  current_price:
                    type: number
                  competitor_prices:
                    type: array
                    items:
                      type: object
                      properties:
                        competitor:
                          type: string
                        price:
                          type: number
                  recommended_price:
                    type: number
                  reasoning:
                    type: string

  # Service 9: 需求预测服务
  /api/v1/service9/demand-forecast:
    get:
      summary: 获取需求预测
      tags: [Demand Forecast Service]
      parameters:
        - name: product_id
          in: query
          required: true
          schema:
            type: integer
        - name: days_ahead
          in: query
          schema:
            type: integer
            default: 30
      responses:
        '200':
          description: 预测成功
          content:
            application/json:
              schema:
                type: object
                properties:
                  predicted_demand:
                    type: array
                    items:
                      type: object
                      properties:
                        date:
                          type: string
                        quantity:
                          type: number
                  confidence_interval:
                    type: object
                    properties:
                      lower:
                        type: number
                      upper:
                        type: number
                  inventory_recommendation:
                    type: string

  # 基础产品管理API
  /api/v1/products:
    get:
      summary: 获取产品列表
      tags: [Product Management]
      parameters:
        - name: category
          in: query
          schema:
            type: string
        - name: limit
          in: query
          schema:
            type: integer
            default: 20
        - name: offset
          in: query
          schema:
            type: integer
            default: 0
      responses:
        '200':
          description: 产品列表
          content:
            application/json:
              schema:
                type: object
                properties:
                  products:
                    type: array
                    items:
                      $ref: '#/components/schemas/Product'
                  total:
                    type: integer

    post:
      summary: 创建新产品
      tags: [Product Management]
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/ProductInput'
      responses:
        '201':
          description: 产品创建成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Product'

  /api/v1/products/{product_id}:
    get:
      summary: 获取产品详情
      tags: [Product Management]
      parameters:
        - name: product_id
          in: path
          required: true
          schema:
            type: integer
      responses:
        '200':
          description: 产品详情
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Product'

  # 用户认证API
  /api/v1/auth/login:
    post:
      summary: 用户登录
      tags: [Authentication]
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                email:
                  type: string
                password:
                  type: string
      responses:
        '200':
          description: 登录成功
          content:
            application/json:
              schema:
                type: object
                properties:
                  access_token:
                    type: string
                  user:
                    $ref: '#/components/schemas/User'

components:
  schemas:
    Product:
      type: object
      properties:
        id:
          type: integer
        name:
          type: string
        description:
          type: string
        price:
          type: number
        category:
          type: string
        image_url:
          type: string
        features:
          type: string
          description: 逗号分隔的产品特性
        specifications:
          type: object
          additionalProperties: true
        created_at:
          type: string
          format: date-time
        updated_at:
          type: string
          format: date-time

    ProductInput:
      type: object
      required: [name, price, category]
      properties:
        name:
          type: string
        description:
          type: string
        price:
          type: number
        category:
          type: string
        image_url:
          type: string
        features:
          type: string
        specifications:
          type: object
          additionalProperties: true

    User:
      type: object
      properties:
        id:
          type: integer
        email:
          type: string
        role:
          type: string
          enum: [consumer, merchant, admin]
        profile:
          type: object
          properties:
            name:
              type: string
            avatar:
              type: string
            phone:
              type: string
        preferences:
          type: object
        created_at:
          type: string
          format: date-time
        last_login:
          type: string
          format: date-time

  securitySchemes:
    BearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT
```

---

**详细API设计说明**:
- **RESTful设计**: 遵循REST原则，使用标准HTTP方法和状态码
- **微服务路由**: 每个服务使用独立的路径前缀 `/api/v1/service{N}/`
- **统一错误处理**: 所有API返回统一的错误响应格式
- **认证机制**: 使用JWT Bearer Token认证
- **文件上传**: 视觉搜索和内容生成服务支持multipart/form-data
- **分页支持**: 产品列表API支持limit/offset分页
- **数据验证**: 所有请求都有明确的schema定义和验证规则
- **需要验证的假设**: API Gateway的路由转发性能、文件上传大小限制、认证Token过期策略。

---

## Components

基于架构模式、技术栈和数据模型，定义全栈系统的主要逻辑组件：

### Component List

#### API Gateway (API网关)

**Responsibility**: 统一入口点，处理所有外部请求的路由、认证和限流

**Key Interfaces**:
- `/api/v1/service1/*` → Service 1 (端口9001)
- `/api/v1/service2/*` → Service 2 (端口9002)
- `/api/v1/service3/*` → Service 3 (端口9003)
- `/api/v1/service4/*` → Service 4 (端口9004)
- `/api/v1/service5/*` → Service 5 (端口9005)
- `/api/v1/service6/*` → Service 6 (端口9006)
- `/api/v1/service7/*` → Service 7 (端口9007)
- `/api/v1/service8/*` → Service 8 (端口9008)
- `/api/v1/service9/*` → Service 9 (端口9009)

**Dependencies**: FastAPI, JWT认证库
**Technology Stack**: FastAPI (Python 3.8+)

#### Search Service (Service 1: NLU)

**Responsibility**: 自然语言理解，查询解析，实体提取，搜索结果排序

**Key Interfaces**:
- `POST /search` - 接收自然语言查询
- `POST /entities/extract` - 从查询中提取实体
- `POST /results/rank` - 对搜索结果进行相关性排序

**Dependencies**: Gemini 2.5 Flash API, SQLite, 模板管理系统
**Technology Stack**: FastAPI + Python + Gemini API客户端

#### Product QA Service (Service 2: 产品问答)

**Responsibility**: 基于产品数据回答用户问题，支持多轮对话

**Key Interfaces**:
- `POST /products/{product_id}/qa` - 产品问答
- `GET /products/{product_id}/qa-data` - 获取产品QA数据
- `POST /conversation/continue` - 继续对话

**Dependencies**: Gemini 2.5 Flash API, SQLite, 产品数据库
**Technology Stack**: FastAPI + Python + Gemini API客户端

#### Visual Search Service (Service 3: 视觉搜索)

**Responsibility**: 图像分析，特征提取，相似产品搜索

**Key Interfaces**:
- `POST /visual-search` - 上传图片进行搜索
- `POST /images/analyze` - 提取图像特征
- `POST /products/similar` - 查找相似产品

**Dependencies**: Gemini Vision API, SQLite, 文件系统
**Technology Stack**: FastAPI + Python + Gemini Vision API

#### Recommendation Engine (Service 4: 推荐引擎)

**Responsibility**: 用户行为分析，偏好建模，个性化推荐

**Key Interfaces**:
- `GET /recommendations` - 获取个性化推荐
- `POST /behavior/track` - 记录用户行为
- `POST /preferences/update` - 更新用户偏好

**Dependencies**: Gemini 2.5 Flash API, SQLite, 用户行为数据
**Technology Stack**: FastAPI + Python + Gemini API客户端

#### Content Generation Service (Service 5: 内容生成)

**Responsibility**: 产品描述生成，SEO优化，内容管理

**Key Interfaces**:
- `POST /generate-description` - 生成产品描述
- `POST /content/optimize` - 优化现有内容
- `GET /templates/list` - 获取内容模板

**Dependencies**: Gemini 2.5 Flash API, 文件系统, 产品数据
**Technology Stack**: FastAPI + Python + Gemini Vision API

#### Complaint Analysis Service (Service 6: 投诉分析)

**Responsibility**: 投诉分类，情感分析，优先级排序

**Key Interfaces**:
- `POST /complaints/analyze` - 分析投诉
- `POST /sentiment/analyze` - 情感分析
- `POST /priority/calculate` - 计算优先级

**Dependencies**: Gemini 2.5 Flash API, SQLite, 投诉数据
**Technology Stack**: FastAPI + Python + Gemini API客户端

#### Customer Service Bot (Service 7: 客服机器人)

**Responsibility**: 自动客服，意图识别，对话管理，升级处理

**Key Interfaces**:
- `POST /customer-service/chat` - 客服对话
- `POST /intent/identify` - 意图识别
- `POST /escalation/create` - 创建升级工单

**Dependencies**: Gemini 2.5 Flash API, SQLite, 订单数据
**Technology Stack**: FastAPI + Python + Gemini API客户端

#### Price Intelligence Service (Service 8: 价格智能)

**Responsibility**: 价格监控，竞争分析，价格建议

**Key Interfaces**:
- `GET /price-analysis` - 获取价格分析
- `POST /competitors/track` - 跟踪竞争价格
- `POST /recommendations/generate` - 生成价格建议

**Dependencies**: Gemini 2.5 Flash API, SQLite, 价格数据
**Technology Stack**: FastAPI + Python + Gemini API客户端

#### Demand Forecast Service (Service 9: 需求预测)

**Responsibility**: 需求预测，趋势分析，库存优化建议

**Key Interfaces**:
- `GET /demand-forecast` - 获取需求预测
- `POST /trends/analyze` - 分析市场趋势
- `POST /inventory/optimize` - 库存优化建议

**Dependencies**: Gemini 2.5 Flash API, SQLite, 历史数据
**Technology Stack**: FastAPI + Python + Gemini API客户端

### Component Diagrams

```mermaid
graph TB
    subgraph "前端层"
        UI[React Components<br/>Next.js Pages<br/>State Management]
    end

    subgraph "API Gateway"
        GW[FastAPI Gateway<br/>认证 & 路由<br/>限流 & 监控]
    end

    subgraph "AI服务层"
        S1[NLU Service<br/>查询理解]
        S2[Product QA<br/>智能问答]
        S3[Visual Search<br/>图像识别]
        S4[Recommendation<br/>个性化推荐]
        S5[Content Gen<br/>描述生成]
        S6[Complaint<br/>投诉分析]
        S7[Chatbot<br/>客服机器人]
        S8[Price Intel<br/>价格智能]
        S9[Demand Forecast<br/>需求预测]
    end

    subgraph "数据层"
        DB[(SQLite<br/>统一数据库)]
        FILES[文件系统<br/>图片存储]
        TEMPLATES[模板系统<br/>提示词管理]
    end

    subgraph "外部服务"
        GEMINI[Gemini API<br/>AI模型]
    end

    UI --> GW
    GW --> S1
    GW --> S2
    GW --> S3
    GW --> S4
    GW --> S5
    GW --> S6
    GW --> S7
    GW --> S8
    GW --> S9

    S1 --> DB
    S1 --> TEMPLATES
    S2 --> DB
    S2 --> TEMPLATES
    S3 --> DB
    S3 --> FILES
    S3 --> TEMPLATES
    S4 --> DB
    S4 --> TEMPLATES
    S5 --> DB
    S5 --> FILES
    S5 --> TEMPLATES
    S6 --> DB
    S6 --> TEMPLATES
    S7 --> DB
    S7 --> TEMPLATES
    S8 --> DB
    S8 --> TEMPLATES
    S9 --> DB
    S9 --> TEMPLATES

    S1 -.-> GEMINI
    S2 -.-> GEMINI
    S3 -.-> GEMINI
    S4 -.-> GEMINI
    S5 -.-> GEMINI
    S6 -.-> GEMINI
    S7 -.-> GEMINI
    S8 -.-> GEMINI
    S9 -.-> GEMINI
```

---

**详细组件设计说明**:
- **服务职责分离**: 每个微服务专注于单一业务功能，遵循单一职责原则
- **统一技术栈**: 所有服务使用FastAPI + Python技术栈，便于维护和部署
- **模板管理**: 统一的模板系统管理Gemini API调用，提高一致性和可维护性
- **数据访问**: 所有服务共享SQLite数据库，通过Repository模式访问数据
- **错误处理**: 统一的错误处理机制，包含指数退避重试策略
- **需要验证的假设**: 微服务间通信延迟、数据库并发访问冲突、Gemini API调用限制。

---

## External APIs

基于PRD要求和组件设计，定义系统集成的外部API服务：

### OpenRouter API - Gemini 2.5 Flash

- **Purpose**: AI模型核心服务，通过OpenRouter中转访问Google Gemini 2.5 Flash
- **Documentation**: https://openrouter.ai/docs
- **Base URL(s)**: https://openrouter.ai/api
- **Authentication**: API Key认证 (已在.env中配置)
- **Rate Limits**: 根据OpenRouter服务等级和配额限制

**Key Endpoints Used**:
- `POST /v1/chat/completions` - 聊天完成接口（文本分析、问答、推荐等）
- `POST /v1/completions` - 文本完成接口
- Vision API功能通过模型的多模态能力实现

**Environment Configuration**:
```
LLM_BASE_URL=https://openrouter.ai/api
LLM_API_KEY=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
LLM_MODEL=google/gemini-2.5-flash
SECRET_KEY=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
```

**Integration Notes**:
- 通过OpenRouter中转调用Gemini 2.5 Flash模型
- 支持1M token上下文窗口
- 实现指数退避重试机制（2秒→3秒→5秒超时）
- 所有API调用都通过模板系统标准化
- 记录完整的请求和响应日志用于调试和监控
- 实现调用缓存机制优化性能和成本
- OpenRouter提供统一的API格式，简化了集成复杂度

---

**详细集成设计说明**:
- **OpenRouter优势**: 提供稳定的API中转服务，统一的错误处理，简化的认证流程
- **API Key管理**: 通过环境变量安全存储，支持开发/生产环境不同配置
- **成本控制**: OpenRouter提供用量监控和费用控制功能
- **错误处理**: 实现优雅降级，当API不可用时切换到基础功能
- **性能优化**: 使用OpenRouter的连接池和优化机制
- **监控告警**: 设置API调用成功率、响应时间等关键指标的监控
- **需要验证的假设**: OpenRouter服务稳定性、响应时间、模型访问限制、费用控制有效性。

这个配置使得AI服务的集成更加稳定和可控，同时保持了Gemini 2.5 Flash的强大功能。

---

## Core Workflows

使用序列图展示关键系统工作流程，说明用户操作如何触发系统内部的交互：

### Workflow 1: 自然语言产品搜索流程

```mermaid
sequenceDiagram
    participant U as 用户
    participant UI as 前端界面
    participant GW as API Gateway
    participant S1 as NLU Service
    participant DB as SQLite
    participant GEM as Gemini API

    U->>UI: 输入自然语言查询
    UI->>GW: POST /api/v1/service1/search
    GW->>S1: 转发搜索请求

    S1->>GEM: 发送实体提取模板
    GEM-->>S1: 返回提取的实体
    S1->>DB: 根据实体查询产品
    DB-->>S1: 返回匹配产品列表

    S1->>GEM: 发送相关性排序模板
    GEM-->>S1: 返回排序结果和解释
    S1->>DB: 记录搜索日志
    S1-->>GW: 返回最终搜索结果
    GW-->>UI: 返回搜索结果
    UI-->>U: 显示排序后的产品
```

### Workflow 2: 产品问答流程

```mermaid
sequenceDiagram
    participant U as 用户
    participant UI as 产品页面
    participant GW as API Gateway
    participant S2 as Product QA Service
    participant DB as SQLite
    participant GEM as Gemini API

    U->>UI: 点击"Ask a Question"
    UI->>U: 显示问题输入框
    U->>UI: 输入问题并提交
    UI->>GW: POST /api/v1/service2/products/{id}/qa
    GW->>S2: 转发问答请求

    S2->>DB: 获取产品数据
    DB-->>S2: 返回产品信息和规格
    S2->>GEM: 发送问答模板和产品数据
    GEM-->>S2: 返回答案和来源

    S2->>DB: 记录问答日志
    S2-->>GW: 返回答案
    GW-->>UI: 返回答案
    UI-->>U: 显示答案和来源
```

### Workflow 3: 视觉搜索流程

```mermaid
sequenceDiagram
    participant U as 用户
    participant UI as 搜索页面
    participant GW as API Gateway
    participant S3 as Visual Search Service
    participant FS as 文件系统
    participant DB as SQLite
    participant GEM as Gemini API

    U->>UI: 点击"Search by Image"
    UI->>U: 显示文件选择器
    U->>UI: 选择图片文件
    UI->>GW: POST /api/v1/service3/visual-search
    GW->>S3: 转发图片和搜索请求

    S3->>FS: 保存上传的图片
    FS-->>S3: 返回文件路径
    S3->>GEM: 发送图片进行特征提取
    GEM-->>S3: 返回视觉特征

    S3->>DB: 根据特征查询相似产品
    DB-->>S3: 返回候选产品列表
    S3->>GEM: 发送相似性评分请求
    GEM-->>S3: 返回相似度评分

    S3->>DB: 记录搜索日志
    S3-->>GW: 返回相似产品结果
    GW-->>UI: 返回搜索结果
    UI-->>U: 显示相似产品和评分
```

### Workflow 4: 个性化推荐流程

```mermaid
sequenceDiagram
    participant U as 用户
    participant UI as 推荐页面
    participant GW as API Gateway
    participant S4 as Recommendation Service
    participant DB as SQLite
    participant GEM as Gemini API

    UI->>GW: GET /api/v1/service4/recommendations?user_id={id}
    GW->>S4: 转发推荐请求

    S4->>DB: 查询用户行为数据
    DB-->>S4: 返回偏好、购买、浏览记录
    S4->>DB: 构建候选产品集
    DB-->>S4: 返回10个候选产品

    S4->>GEM: 发送偏好分析和推荐请求
    GEM-->>S4: 返回推荐排序和理由

    S4->>DB: 记录推荐日志
    S4-->>GW: 返回Top 5推荐
    GW-->>UI: 返回推荐结果
    UI-->>U: 显示个性化推荐
```

### Workflow 5: 客服机器人对话流程

```mermaid
sequenceDiagram
    participant U as 用户
    participant UI as 聊天界面
    participant GW as API Gateway
    participant S7 as Customer Service Bot
    participant DB as SQLite
    participant GEM as Gemini API

    U->>UI: 输入客服问题
    UI->>GW: POST /api/v1/service7/customer-service/chat
    GW->>S7: 转发对话请求

    S7->>GEM: 发送意图识别请求
    GEM-->>S7: 返回意图分类

    alt 意图为物流问题
        S7->>DB: 查询用户订单和物流信息
        DB-->>S7: 返回相关订单数据
        S7->>GEM: 发送物流问题响应请求
        GEM-->>S7: 返回具体回答
    else 其他问题
        S7->>DB: 记录问题到人工客服队列
        S7-->>GEM: 返回升级响应
    end

    S7->>DB: 记录对话日志
    S7-->>GW: 返回响应
    GW-->>UI: 返回回答
    UI-->>U: 显示客服回复
```

### Workflow 6: 投诉分析流程

```mermaid
sequenceDiagram
    participant M as 商家
    participant UI as 管理界面
    participant GW as API Gateway
    participant S6 as Complaint Analysis Service
    participant DB as SQLite
    participant GEM as Gemini API

    M->>UI: 查看新投诉
    UI->>GW: POST /api/v1/service6/complaints/analyze
    GW->>S6: 转发投诉分析请求

    S6->>GEM: 发送情感分析模板
    GEM-->>S6: 返回情感分类结果
    S6->>GEM: 发送紧急程度分类模板
    GEM-->>S6: 返回紧急程度评级
    S6->>GEM: 发送投诉类别分类模板
    GEM-->>S6: 返回类别分类结果

    S6->>S6: 计算优先级分数
    S6->>DB: 更新投诉记录
    DB-->>S6: 确认更新成功

    S6-->>GW: 返回分析结果
    GW-->>UI: 返回优先级和分类
    UI-->>M: 显示分析结果和处理建议
```

### Workflow 7: 内容生成流程

```mermaid
sequenceDiagram
    participant M as 商家
    participant UI as 内容管理界面
    participant GW as API Gateway
    participant S5 as Content Generation Service
    participant FS as 文件系统
    participant DB as SQLite
    participant GEM as Gemini API

    M->>UI: 上传产品图片和基本信息
    UI->>GW: POST /api/v1/service5/generate-description
    GW->>S5: 转发内容生成请求

    S5->>FS: 保存产品图片
    FS-->>S5: 返回文件路径
    S5->>GEM: 发送视觉特征提取请求
    GEM-->>S5: 返回视觉特征分析

    S5->>GEM: 发送SEO描述生成请求
    GEM-->>S5: 返回SEO优化描述

    S5->>DB: 保存生成的描述
    DB-->>S5: 确认保存成功

    S5-->>GW: 返回生成结果
    GW-->>UI: 返回产品描述
    UI-->>M: 显示生成的内容供审核
```

### Workflow 8: 价格智能分析流程

```mermaid
sequenceDiagram
    participant A as 系统管理员
    participant UI as 管理仪表板
    participant GW as API Gateway
    participant S8 as Price Intelligence Service
    participant DB as SQLite
    participant GEM as Gemini API

    Note over S8,DB: 定时任务每6小时执行

    S8->>DB: 查询产品价格数据
    DB-->>S8: 返回我方产品价格

    S8->>S8: 生成竞争对手测试价格
    S8->>DB: 保存竞争对手价格数据
    DB-->>S8: 确认保存成功

    S8->>GEM: 发送价格分析请求
    GEM-->>S8: 返回价格分析和建议

    S8->>DB: 保存分析结果
    DB-->>S8: 确认保存成功

    A->>UI: 查看价格建议
    UI->>GW: GET /api/v1/service8/price-analysis
    GW->>S8: 获取价格分析数据
    S8-->>GW: 返回分析结果
    GW-->>UI: 返回价格建议
    UI-->>A: 显示价格建议供审核
```

### Workflow 9: 需求预测流程

```mermaid
sequenceDiagram
    participant A as 系统管理员
    participant UI as 预测报告界面
    participant GW as API Gateway
    participant S9 as Demand Forecast Service
    participant DB as SQLite
    participant GEM as Gemini API

    Note over S9,DB: 定时任务每天执行

    S9->>DB: 查询历史销售数据
    DB-->>S9: 返回销售记录

    S9->>S9: 生成市场趋势测试数据
    S9->>DB: 保存趋势数据
    DB-->>S9: 确认保存成功

    S9->>GEM: 发送需求预测请求
    GEM-->>S9: 返回预测结果和建议

    S9->>DB: 保存预测结果
    DB-->>S9: 确认保存成功

    A->>UI: 查看需求预测报告
    UI->>GW: GET /api/v1/service9/demand-forecast
    GW->>S9: 获取预测数据
    S9-->>GW: 返回预测结果
    GW-->>UI: 返回预测报告
    UI-->>A: 显示需求预测和建议
```

---

**详细工作流设计说明**:
- **错误处理**: 每个工作流都包含错误处理分支，当API调用失败时进行降级处理
- **日志记录**: 所有关键操作都会记录到数据库，支持问题追踪和系统优化
- **缓存策略**: 相同的查询结果会被缓存，减少API调用成本和提高响应速度
- **并发控制**: 使用异步处理确保用户界面的响应性
- **数据一致性**: 通过事务确保数据库操作的原子性
- **需要验证的假设**: API调用延迟对用户体验的影响、数据库查询性能、错误恢复机制的有效性。

---

## Database Schema

基于概念数据模型，创建具体的SQLite数据库结构：

### Database Schema Design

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

## Frontend Architecture

基于Next.js框架和简化的TypeScript使用，定义前端特定的架构细节：

### Component Architecture

#### Component Organization

```
apps/web/src/
├── components/           # UI组件
│   ├── ui/              # 基础UI组件
│   │   ├── Button/
│   │   ├── Input/
│   │   ├── Modal/
│   │   └── Card/
│   ├── layout/          # 布局组件
│   │   ├── Header/
│   │   ├── Sidebar/
│   │   └── Footer/
│   ├── features/        # 功能组件
│   │   ├── Search/
│   │   ├── ProductCard/
│   │   ├── ChatWidget/
│   │   └── RecommendationList/
│   └── pages/           # 页面组件
│       ├── Home/
│       ├── Search/
│       ├── ProductDetail/
│       └── Dashboard/
├── hooks/               # 自定义React Hooks
├── services/            # API客户端服务
├── stores/              # Zustand状态管理
├── styles/              # 全局样式和主题
├── utils/               # 前端工具函数
└── types/               # TypeScript类型定义
```

#### Component Template

```typescript
// components/features/Search/SearchInput.tsx
import React, { useState } from 'react';
import { useSearchStore } from '@/stores/searchStore';

interface SearchInputProps {
  placeholder?: string;
  onSearch?: (query: string) => void;
}

export const SearchInput: React.FC<SearchInputProps> = ({
  placeholder = "Search products...",
  onSearch
}) => {
  const [query, setQuery] = useState('');
  const { isSearching, searchProducts } = useSearchStore();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      await searchProducts(query);
      onSearch?.(query);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="search-input">
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder={placeholder}
        disabled={isSearching}
        className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2"
      />
      <button
        type="submit"
        disabled={isSearching || !query.trim()}
        className="ml-2 px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50"
      >
        {isSearching ? 'Searching...' : 'Search'}
      </button>
    </form>
  );
};
```

### State Management Architecture

#### State Structure

```typescript
// stores/searchStore.ts
import { create } from 'zustand';
import { Product } from '@/types/product';

interface SearchState {
  // 状态
  query: string;
  results: Product[];
  isSearching: boolean;
  error: string | null;
  suggestions: string[];

  // 操作
  setQuery: (query: string) => void;
  searchProducts: (query: string) => Promise<void>;
  clearResults: () => void;
  setError: (error: string | null) => void;
}

export const useSearchStore = create<SearchState>((set, get) => ({
  // 初始状态
  query: '',
  results: [],
  isSearching: false,
  error: null,
  suggestions: [],

  // 操作实现
  setQuery: (query) => set({ query }),

  searchProducts: async (query) => {
    set({ isSearching: true, error: null });
    try {
      const response = await fetch('/api/v1/service1/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query })
      });

      if (!response.ok) throw new Error('Search failed');

      const data = await response.json();
      set({ results: data.results, isSearching: false });
    } catch (error) {
      set({ error: error.message, isSearching: false });
    }
  },

  clearResults: () => set({ results: [], query: '', error: null }),
  setError: (error) => set({ error })
}));
```

#### State Management Patterns

- **简单状态**: 使用useState管理组件本地状态
- **共享状态**: 使用Zustand管理跨组件状态
- **异步状态**: 在Zustand store中处理API调用和加载状态
- **错误处理**: 统一的错误状态管理
- **乐观更新**: 在用户操作时立即更新UI，然后同步到后端

### Routing Architecture

#### Route Organization

```
pages/
├── index.tsx                    # 首页
├── search/
│   ├── index.tsx               # 搜索结果页
│   └── [query].tsx             # 动态搜索页面
├── products/
│   ├── [id].tsx                # 产品详情页
│   └── category/[category].tsx # 分类页面
├── account/
│   ├── profile.tsx             # 用户资料
│   ├── orders.tsx              # 订单历史
│   └── preferences.tsx         # 用户偏好
├── merchant/
│   ├── dashboard.tsx           # 商家仪表板
│   ├── products/
│   │   ├── list.tsx           # 产品列表
│   │   ├── new.tsx            # 新建产品
│   │   └── [id]/edit.tsx      # 编辑产品
│   └── complaints.tsx         # 投诉管理
├── admin/
│   ├── dashboard.tsx          # 管理员仪表板
│   ├── analytics.tsx          # 数据分析
│   ├── pricing.tsx            # 价格管理
│   └── forecasts.tsx          # 需求预测
├── api/                       # API路由
│   ├── auth/
│   └── products/
└── _app.tsx                   # 根组件
```

#### Protected Route Pattern

```typescript
// components/auth/ProtectedRoute.tsx
import React from 'react';
import { useAuthStore } from '@/stores/authStore';
import { useRouter } from 'next/router';
import { useEffect } from 'react';

interface ProtectedRouteProps {
  children: React.ReactNode;
  requiredRole?: 'consumer' | 'merchant' | 'admin';
}

export const ProtectedRoute: React.FC<ProtectedRouteProps> = ({
  children,
  requiredRole
}) => {
  const { user, isAuthenticated } = useAuthStore();
  const router = useRouter();

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login');
      return;
    }

    if (requiredRole && user?.role !== requiredRole) {
      router.push('/unauthorized');
    }
  }, [isAuthenticated, user, requiredRole, router]);

  if (!isAuthenticated || (requiredRole && user?.role !== requiredRole)) {
    return <div>Loading...</div>;
  }

  return <>{children}</>;
};
```

### Frontend Services Layer

#### API Client Setup

```typescript
// services/apiClient.ts
import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:9000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器 - 添加认证token
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// 响应拦截器 - 统一错误处理
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

#### Service Example

```typescript
// services/productService.ts
import { apiClient } from './apiClient';
import { Product } from '@/types/product';

export const productService = {
  async getProducts(params?: {
    category?: string;
    limit?: number;
    offset?: number;
  }): Promise<{ products: Product[]; total: number }> {
    const response = await apiClient.get('/api/v1/products', { params });
    return response.data;
  },

  async getProduct(id: number): Promise<Product> {
    const response = await apiClient.get(`/api/v1/products/${id}`);
    return response.data;
  },

  async createProduct(productData: Partial<Product>): Promise<Product> {
    const response = await apiClient.post('/api/v1/products', productData);
    return response.data;
  },

  async updateProduct(id: number, productData: Partial<Product>): Promise<Product> {
    const response = await apiClient.put(`/api/v1/products/${id}`, productData);
    return response.data;
  }
};
```

---

**详细前端架构说明**:
- **组件设计**: 采用原子设计理念，从基础UI组件到复杂功能组件的层次化组织
- **状态管理**: 使用Zustand提供简单而强大的状态管理，避免Redux的复杂性
- **路由保护**: 实现基于角色的路由保护，确保不同用户角色的访问权限
- **API集成**: 统一的API客户端设计，包含认证、错误处理和拦截器
- **TypeScript使用**: 保持类型定义简单，专注于API数据模型的类型安全
- **需要验证的假设**: 组件重用性、状态管理性能、路由保护的安全性、API错误恢复机制。

---

## Backend Architecture

基于FastAPI + Python 3.8+和微服务架构，定义后端特定的架构细节：

### Service Architecture

#### Serverless Architecture

基于PRD的无服务器部署要求，采用FastAPI的轻量级部署模式：

##### Function Organization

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

##### Function Template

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

### Database Architecture

#### Schema Design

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

#### Data Access Layer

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

### Authentication and Authorization

#### Auth Flow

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

#### Middleware/Guards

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

## Unified Project Structure

创建支持前端和后端的Monorepo结构，适应选择的工具和框架：

```
ai-ecommerce/
├── .github/                           # CI/CD工作流
│   └── workflows/
│       ├── ci.yaml                   # 持续集成
│       └── deploy.yaml               # 部署流程
├── apps/                              # 应用程序包
│   ├── web/                          # 前端应用
│   │   ├── src/
│   │   │   ├── components/           # UI组件
│   │   │   │   ├── ui/              # 基础UI组件
│   │   │   │   ├── layout/          # 布局组件
│   │   │   │   ├── features/        # 功能组件
│   │   │   │   └── pages/           # 页面组件
│   │   │   ├── hooks/               # 自定义React Hooks
│   │   │   ├── services/            # API客户端服务
│   │   │   ├── stores/              # Zustand状态管理
│   │   │   ├── styles/              # 全局样式/主题
│   │   │   ├── utils/               # 前端工具函数
│   │   │   └── types/               # TypeScript类型定义
│   │   ├── public/                   # 静态资源
│   │   │   ├── images/
│   │   │   └── icons/
│   │   ├── tests/                    # 前端测试
│   │   ├── package.json
│   │   ├── next.config.js
│   │   ├── tailwind.config.js
│   │   └── tsconfig.json
│   └── api/                          # 后端API应用集合
│       ├── gateway/                  # API网关 (端口9000)
│       │   ├── main.py
│       │   ├── middleware/
│       │   ├── routers/
│       │   └── requirements.txt
│       ├── service1/                 # NLU服务 (端口9001)
│       │   ├── main.py
│       │   ├── routers/
│       │   ├── services/
│       │   ├── models/
│       │   ├── templates/
│       │   └── requirements.txt
│       ├── service2/                 # 产品QA服务 (端口9002)
│       │   ├── main.py
│       │   ├── routers/
│       │   ├── services/
│       │   ├── models/
│       │   └── requirements.txt
│       ├── service3/                 # 视觉搜索服务 (端口9003)
│       │   ├── main.py
│       │   ├── routers/
│       │   ├── services/
│       │   ├── models/
│       │   └── requirements.txt
│       ├── service4/                 # 推荐引擎 (端口9004)
│       │   ├── main.py
│       │   ├── routers/
│       │   ├── services/
│       │   ├── models/
│       │   └── requirements.txt
│       ├── service5/                 # 内容生成服务 (端口9005)
│       │   ├── main.py
│       │   ├── routers/
│       │   ├── services/
│       │   ├── models/
│       │   └── requirements.txt
│       ├── service6/                 # 投诉分析服务 (端口9006)
│       │   ├── main.py
│       │   ├── routers/
│       │   ├── services/
│       │   ├── models/
│       │   └── requirements.txt
│       ├── service7/                 # 客服机器人 (端口9007)
│       │   ├── main.py
│       │   ├── routers/
│       │   ├── services/
│       │   ├── models/
│       │   └── requirements.txt
│       ├── service8/                 # 价格智能服务 (端口9008)
│       │   ├── main.py
│       │   ├── routers/
│       │   ├── services/
│       │   ├── models/
│       │   └── requirements.txt
│       ├── service9/                 # 需求预测服务 (端口9009)
│       │   ├── main.py
│       │   ├── routers/
│       │   ├── services/
│       │   ├── models/
│       │   └── requirements.txt
│       └── shared/                   # 共享后端代码
│           ├── __init__.py
│           ├── database.py           # 数据库连接
│           ├── models.py             # SQLAlchemy模型
│           ├── utils.py              # 工具函数
│           ├── exceptions.py         # 自定义异常
│           └── middleware/           # 共享中间件
├── packages/                          # 共享包
│   ├── shared/                       # 共享类型/工具
│   │   ├── src/
│   │   │   ├── types/                # TypeScript接口
│   │   │   │   ├── product.ts
│   │   │   │   ├── user.ts
│   │   │   │   ├── order.ts
│   │   │   │   └── index.ts
│   │   │   ├── constants/            # 共享常量
│   │   │   │   ├── api.ts
│   │   │   │   ├── roles.ts
│   │   │   │   └── index.ts
│   │   │   └── utils/                # 共享工具函数
│   │   │       ├── validation.ts
│   │   │       ├── formatting.ts
│   │   │       └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   ├── ui/                           # 共享UI组件
│   │   ├── src/
│   │   │   ├── Button/
│   │   │   ├── Input/
│   │   │   ├── Modal/
│   │   │   └── index.ts
│   │   ├── package.json
│   │   └── tsconfig.json
│   └── config/                       # 共享配置
│       ├── eslint/
│       │   └── .eslintrc.js
│       ├── typescript/
│       │   └── base.json
│       └── jest/
│           └── jest.config.js
├── infrastructure/                    # 基础设施定义
│   ├── railway/                     # Railway部署配置
│   │   └── railway.json
│   ├── vercel/                      # Vercel部署配置
│   │   └── vercel.json
│   └── scripts/                     # 部署脚本
│       ├── deploy-frontend.sh
│       └── deploy-backend.sh
├── scripts/                          # 构建/部署脚本
│   ├── setup.sh                     # 初始设置脚本
│   ├── dev.sh                       # 开发环境启动脚本
│   ├── build.sh                     # 构建脚本
│   ├── test.sh                      # 测试脚本
│   └── clean.sh                     # 清理脚本
├── docs/                             # 文档
│   ├── prd.md                       # 产品需求文档
│   ├── architecture.md              # 全栈架构文档
│   ├── api/                         # API文档
│   │   ├── service1.md
│   │   ├── service2.md
│   │   └── ...
│   └── deployment/                  # 部署文档
│       ├── development.md
│       └── production.md
├── templates/                        # Gemini提示词模板
│   ├── gemini/
│   │   ├── entity_extraction.template
│   │   ├── relevance_ranking.template
│   │   ├── product_qa.template
│   │   ├── visual_analysis.template
│   │   ├── recommendation.template
│   │   ├── content_generation.template
│   │   ├── complaint_analysis.template
│   │   ├── customer_service.template
│   │   ├── price_analysis.template
│   │   └── demand_forecast.template
│   └── template_manager.py          # 模板管理工具
├── uploads/                          # 本地文件存储
│   ├── products/                    # 产品图片
│   ├── temp/                        # 临时文件
│   └── logs/                        # 日志文件
├── .env.example                      # 环境变量模板
├── .env                              # 环境变量 (本地开发)
├── .gitignore
├── package.json                      # 根package.json (npm workspaces)
├── requirements.txt                  # Python依赖 (开发环境)
├── docker-compose.yml               # 本地开发容器编排
├── README.md
└── LICENSE
```

### 根配置文件

#### package.json (根目录)
```json
{
  "name": "ai-ecommerce",
  "private": true,
  "workspaces": [
    "apps/web",
    "packages/shared",
    "packages/ui",
    "packages/config"
  ],
  "scripts": {
    "dev": "npm run dev:web && npm run dev:api",
    "dev:web": "npm run dev --workspace=apps/web",
    "dev:api": "bash scripts/dev.sh",
    "build": "npm run build --workspace=apps/web",
    "test": "npm run test --workspaces",
    "lint": "npm run lint --workspaces",
    "clean": "bash scripts/clean.sh",
    "setup": "bash scripts/setup.sh"
  },
  "devDependencies": {
    "eslint": "^8.0.0",
    "prettier": "^2.8.0",
    "@typescript-eslint/eslint-plugin": "^5.0.0",
    "@typescript-eslint/parser": "^5.0.0"
  }
}
```

#### .env.example
```bash
# Database configuration
DATABASE_URL=sqlite:///./ecommerce.db

# LLM API configuration (OpenRouter)
LLM_BASE_URL=https://openrouter.ai/api
LLM_API_KEY=your_openrouter_api_key
LLM_MODEL=google/gemini-2.5-flash

# JWT configuration
SECRET_KEY=your_secret_key
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=24

# Frontend configuration
NEXT_PUBLIC_API_URL=http://localhost:9000
NEXT_PUBLIC_APP_URL=http://localhost:8000

# File upload configuration
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760  # 10MB

# Logging configuration
LOG_LEVEL=INFO
LOG_FILE=./uploads/logs/app.log
```

---

**详细项目结构说明**:
- **Monorepo组织**: 使用npm workspaces管理前端和共享代码，Python服务独立管理
- **微服务结构**: 9个独立的FastAPI服务，每个都有自己的依赖和配置
- **共享代码**: TypeScript类型定义和工具函数在前端和后端间共享
- **模板管理**: 统一的Gemini API提示词模板系统，支持版本控制
- **开发工具**: 完整的脚本集合，支持开发、测试、构建和部署
- **文件存储**: 本地文件系统存储图片和日志，符合PRD要求
- **需要验证的假设**: npm workspaces与Python项目的集成效果、文件权限管理、服务启动顺序。

---

## Development Workflow

Define the development setup and workflow for the fullstack application:

### Local Development Setup

#### Prerequisites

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

#### Initial Setup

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

#### Development Commands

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

### Environment Configuration

#### Required Environment Variables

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

### Development Scripts

#### scripts/setup.sh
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

#### scripts/dev.sh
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

#### scripts/create_sample_data.py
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

## Deployment Architecture

基于本地开发和云端部署的简化策略：

### Deployment Strategy

**Frontend Deployment:**
- **Platform**: 支持本地开发和云端部署
- **Build Command**: `npm run build`
- **Output Directory**: `.next`

**Backend Deployment:**
- **Platform**: 支持本地开发和云端无服务器部署
- **Build Command**: `pip install -r requirements.txt`
- **Deployment Method**: FastAPI应用，使用SQLite数据库

### Environment

| Environment | Frontend URL | Backend URL | Purpose |
|-------------|--------------|-------------|---------|
| Development | http://localhost:8000 | http://localhost:9000 | Local development |

### Local Production Setup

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

### Database Setup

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

### Docker Support (可选)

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

## Project Summary

本项目全栈架构文档已成功完成，定义了智能零售和电商代理系统的完整技术架构：

### 核心成就
- **9个独立微服务**，每个对应一个核心AI功能
- **完整的前后端架构**，基于Next.js + TypeScript(简化) + FastAPI + Python
- **统一SQLite数据库**，简化部署和数据管理
- **OpenRouter中转的Gemini 2.5 Flash AI集成**，稳定可靠的AI服务
- **Monorepo项目结构**，支持代码共享和统一管理

### 关键特性
- **PRD完全遵循**: 严格按照产品需求文档的技术要求设计
- **快速原型开发**: 专注本地开发和简单的部署策略
- **TypeScript折中使用**: 保持类型安全而不增加开发复杂性
- **模块化架构**: 微服务设计支持独立开发和扩展
- **完整的开发工具**: 自动化脚本支持开发、测试和部署

### 技术栈总结
- **前端**: Next.js 14 + JavaScript(ES2022+) + Tailwind CSS + Zustand
- **后端**: FastAPI + Python 3.8+ + SQLite + Pydantic
- **AI服务**: OpenRouter (Google Gemini 2.5 Flash)
- **开发工具**: npm workspaces + Python虚拟环境 + GitHub Actions

### 开发就绪状态
该架构文档为开发团队提供了完整的实施指导，包括：
- 详细的项目结构和工作流程
- 完整的数据模型和API规范
- 自动化的开发环境设置
- 统一的代码组织和部署策略

**系统已准备好进入下一阶段：开发实施。**

---

**Architecture Document Version**: v1.0
**Created Date**: 2025-10-27
**Author**: Architect Agent (Winston)
**Status**: Architecture Design Complete, Ready for Development
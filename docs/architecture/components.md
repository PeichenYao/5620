# Components

基于架构模式、技术栈和数据模型，定义全栈系统的主要逻辑组件：

## Component List

### API Gateway (API网关)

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

### Search Service (Service 1: NLU)

**Responsibility**: 自然语言理解，查询解析，实体提取，搜索结果排序

**Key Interfaces**:
- `POST /search` - 接收自然语言查询
- `POST /entities/extract` - 从查询中提取实体
- `POST /results/rank` - 对搜索结果进行相关性排序

**Dependencies**: Gemini 2.5 Flash API, SQLite, 模板管理系统
**Technology Stack**: FastAPI + Python + Gemini API客户端

### Product QA Service (Service 2: 产品问答)

**Responsibility**: 基于产品数据回答用户问题，支持多轮对话

**Key Interfaces**:
- `POST /products/{product_id}/qa` - 产品问答
- `GET /products/{product_id}/qa-data` - 获取产品QA数据
- `POST /conversation/continue` - 继续对话

**Dependencies**: Gemini 2.5 Flash API, SQLite, 产品数据库
**Technology Stack**: FastAPI + Python + Gemini API客户端

### Visual Search Service (Service 3: 视觉搜索)

**Responsibility**: 图像分析，特征提取，相似产品搜索

**Key Interfaces**:
- `POST /visual-search` - 上传图片进行搜索
- `POST /images/analyze` - 提取图像特征
- `POST /products/similar` - 查找相似产品

**Dependencies**: Gemini Vision API, SQLite, 文件系统
**Technology Stack**: FastAPI + Python + Gemini Vision API

### Recommendation Engine (Service 4: 推荐引擎)

**Responsibility**: 用户行为分析，偏好建模，个性化推荐

**Key Interfaces**:
- `GET /recommendations` - 获取个性化推荐
- `POST /behavior/track` - 记录用户行为
- `POST /preferences/update` - 更新用户偏好

**Dependencies**: Gemini 2.5 Flash API, SQLite, 用户行为数据
**Technology Stack**: FastAPI + Python + Gemini API客户端

### Content Generation Service (Service 5: 内容生成)

**Responsibility**: 产品描述生成，SEO优化，内容管理

**Key Interfaces**:
- `POST /generate-description` - 生成产品描述
- `POST /content/optimize` - 优化现有内容
- `GET /templates/list` - 获取内容模板

**Dependencies**: Gemini 2.5 Flash API, 文件系统, 产品数据
**Technology Stack**: FastAPI + Python + Gemini Vision API

### Complaint Analysis Service (Service 6: 投诉分析)

**Responsibility**: 投诉分类，情感分析，优先级排序

**Key Interfaces**:
- `POST /complaints/analyze` - 分析投诉
- `POST /sentiment/analyze` - 情感分析
- `POST /priority/calculate` - 计算优先级

**Dependencies**: Gemini 2.5 Flash API, SQLite, 投诉数据
**Technology Stack**: FastAPI + Python + Gemini API客户端

### Customer Service Bot (Service 7: 客服机器人)

**Responsibility**: 自动客服，意图识别，对话管理，升级处理

**Key Interfaces**:
- `POST /customer-service/chat` - 客服对话
- `POST /intent/identify` - 意图识别
- `POST /escalation/create` - 创建升级工单

**Dependencies**: Gemini 2.5 Flash API, SQLite, 订单数据
**Technology Stack**: FastAPI + Python + Gemini API客户端

### Price Intelligence Service (Service 8: 价格智能)

**Responsibility**: 价格监控，竞争分析，价格建议

**Key Interfaces**:
- `GET /price-analysis` - 获取价格分析
- `POST /competitors/track` - 跟踪竞争价格
- `POST /recommendations/generate` - 生成价格建议

**Dependencies**: Gemini 2.5 Flash API, SQLite, 价格数据
**Technology Stack**: FastAPI + Python + Gemini API客户端

### Demand Forecast Service (Service 9: 需求预测)

**Responsibility**: 需求预测，趋势分析，库存优化建议

**Key Interfaces**:
- `GET /demand-forecast` - 获取需求预测
- `POST /trends/analyze` - 分析市场趋势
- `POST /inventory/optimize` - 库存优化建议

**Dependencies**: Gemini 2.5 Flash API, SQLite, 历史数据
**Technology Stack**: FastAPI + Python + Gemini API客户端

## Component Diagrams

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

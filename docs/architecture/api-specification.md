# API Specification

基于选择的REST API风格，定义完整的API规范，涵盖所有微服务的端点：

## REST API Specification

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

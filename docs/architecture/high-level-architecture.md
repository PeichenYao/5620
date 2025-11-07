# High Level Architecture

## Technical Summary

这是一个基于Google Gemini 2.5 Flash的智能电商全栈系统，采用微服务架构设计。前端使用Next.js提供响应式用户界面，后端由9个独立的FastAPI微服务组成，每个服务负责特定的AI功能。系统使用SQLite作为统一数据存储，支持本地开发和云端无服务器部署。整体架构强调模块化、可扩展性和快速原型开发，为消费者、商家和管理员提供AI增强的电商体验。

## Platform and Infrastructure Choice

**平台选择**: 基于PRD要求，选择无服务器优先的部署策略

**关键服务**:
- **前端托管**: Next.js优化平台
- **后端无服务器**: FastAPI支持的无服务器平台
- **数据库**: SQLite (所有环境统一)
- **AI服务**: OpenRouter中转的Google Gemini 2.5 Flash API
- **文件存储**: 本地文件系统

**部署区域**: 默认区域，优化全球访问速度

## Repository Structure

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

## High Level Architecture Diagram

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

## Architectural Patterns

- **FastAPI微服务架构**: 9个独立的FastAPI应用，每个服务职责单一，独立部署
- **统一SQLite策略**: 所有服务共享一个SQLite数据库，简化部署和数据管理
- **API Gateway模式**: FastAPI实现的统一入口点，处理路由、认证和负载均衡
- **模板管理模式**: 标准化的Gemini API提示词模板系统，支持版本控制
- **错误处理模式**: 统一的指数退避重试机制 (2秒→3秒→5秒超时)
- **日志追踪模式**: 结构化日志，支持请求追踪和错误监控
- **Rationale**: 基于FastAPI的高性能和异步特性，结合SQLite的简单性，实现快速原型开发和部署。这种架构完全符合PRD的技术要求，同时保持了系统的可扩展性和维护性。

---

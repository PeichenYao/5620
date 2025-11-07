# 源码树结构文档

**版本**: v1.0
**创建日期**: 2025-10-27
**状态**: 已实施

---

## 项目总体结构

本项目采用Monorepo结构，使用npm workspaces管理前端和共享代码。

```
ai-ecommerce/
├── .bmad-core/                    # BMAD核心配置和工具
├── .claude/                       # Claude Code配置
├── docs/                          # 项目文档
│   ├── prd/                       # PRD分片文档
│   ├── architecture/              # 架构文档
│   └── stories/                   # 用户故事
├── apps/                          # 应用程序目录
│   ├── web/                       # Next.js前端应用 (端口8000)
│   └── api/                       # FastAPI后端服务集合
│       ├── gateway/               # API网关服务 (端口9000)
│       ├── service1/              # NLU服务 (端口9001)
│       ├── service2/              # 视觉搜索服务 (端口9002)
│       ├── service3/              # 产品匹配服务 (端口9003)
│       ├── service4/              # 推荐服务 (端口9004)
│       ├── service5/              # 内容生成服务 (端口9005)
│       ├── service6/              # 客户服务服务 (端口9006)
│       ├── service7/              # 分析服务 (端口9007)
│       ├── service8/              # 管理服务 (端口9008)
│       └── shared/                # 共享后端代码
├── packages/                      # 共享包
│   └── shared/                    # 前后端共享类型和工具
├── templates/                     # AI提示词模板
│   └── gemini/                    # Gemini API提示词
├── uploads/                       # 本地文件存储
│   ├── images/                    # 产品图片
│   ├── logs/                      # 日志文件
│   └── temp/                      # 临时文件
├── scripts/                       # 构建和部署脚本
├── .env.example                   # 环境变量模板
├── .gitignore                     # Git忽略规则
├── package.json                   # 根目录工作区配置
├── README.md                      # 项目说明文档
└── pyproject.toml                 # Python项目配置
```

---

## 前端应用结构 (apps/web/)

Next.js 14应用，使用App Router和Tailwind CSS。

```
apps/web/
├── src/
│   ├── app/                       # App Router页面
│   │   ├── globals.css            # 全局样式
│   │   ├── layout.tsx             # 根布局
│   │   ├── page.tsx               # 首页
│   │   ├── search/                # 搜索页面
│   │   │   └── page.tsx
│   │   ├── products/              # 产品页面
│   │   │   └── [id]/
│   │   │       └── page.tsx
│   │   └── api/                   # API路由
│   │       └── health/
│   │           └── route.ts
│   ├── components/                # React组件
│   │   ├── ui/                    # 基础UI组件
│   │   │   ├── button.tsx
│   │   │   ├── input.tsx
│   │   │   ├── card.tsx
│   │   │   └── modal.tsx
│   │   ├── features/              # 功能组件
│   │   │   ├── search-bar.tsx
│   │   │   ├── product-card.tsx
│   │   │   └── loading-spinner.tsx
│   │   └── pages/                 # 页面组件
│   │       ├── header.tsx
│   │       ├── footer.tsx
│   │       └── sidebar.tsx
│   ├── services/                  # API客户端服务
│   │   ├── api-client.ts          # 统一API客户端
│   │   ├── search-service.ts      # 搜索API服务
│   │   └── product-service.ts     # 产品API服务
│   ├── stores/                    # Zustand状态管理
│   │   ├── search-store.ts        # 搜索状态
│   │   ├── product-store.ts       # 产品状态
│   │   └── user-store.ts          # 用户状态
│   ├── hooks/                     # 自定义React Hooks
│   │   ├── use-search.ts          # 搜索Hook
│   │   └── use-api.ts             # API调用Hook
│   ├── types/                     # TypeScript类型定义
│   │   ├── api.ts                 # API响应类型
│   │   ├── product.ts             # 产品类型
│   │   └── search.ts              # 搜索类型
│   └── utils/                     # 工具函数
│       ├── format.ts              # 格式化工具
│       └── validation.ts          # 验证工具
├── public/                        # 静态资源
│   ├── images/                    # 图片资源
│   └── icons/                     # 图标资源
├── tests/                         # 测试文件
│   ├── __mocks__/                 # Mock文件
│   ├── components/                # 组件测试
│   └── pages/                     # 页面测试
├── package.json                   # 依赖配置
├── next.config.js                 # Next.js配置
├── tailwind.config.js             # Tailwind CSS配置
├── tsconfig.json                  # TypeScript配置
├── jest.config.js                 # Jest测试配置
└── .env.local.example             # 前端环境变量模板
```

---

## 后端服务结构 (apps/api/)

FastAPI微服务架构，每个服务独立运行在不同端口。

```
apps/api/
├── gateway/                       # API网关服务 (端口9000)
│   ├── main.py                    # FastAPI应用入口
│   ├── middleware/                # 中间件
│   │   ├── cors.py                # CORS中间件
│   │   ├── auth.py                # 认证中间件
│   │   └── error.py               # 错误处理中间件
│   ├── routes/                    # 路由定义
│   │   ├── health.py              # 健康检查路由
│   │   └── proxy.py               # 代理路由
│   └── tests/                     # 测试文件
├── shared/                        # 共享后端代码
│   ├── __init__.py
│   ├── database.py                # 数据库连接
│   ├── models.py                  # SQLAlchemy模型
│   ├── schemas.py                 # Pydantic模式
│   ├── dependencies.py            # 依赖注入
│   ├── utils/                     # 工具函数
│   │   ├── logger.py              # 日志工具
│   │   ├── auth.py                # 认证工具
│   │   └── api_client.py          # API客户端工具
│   └── tests/                     # 共享测试代码
├── service1/                      # NLU服务 (端口9001)
│   ├── main.py                    # 服务入口
│   ├── models/                    # NLU模型
│   ├── routes/                    # API路由
│   └── tests/                     # 测试文件
├── service2/                      # 视觉搜索服务 (端口9002)
│   ├── main.py                    # 服务入口
│   ├── image_processing/          # 图像处理
│   ├── routes/                    # API路由
│   └── tests/                     # 测试文件
└── ... (其他服务类似结构)
```

---

## 共享包结构 (packages/shared/)

前后端共享的类型定义和工具函数。

```
packages/shared/
├── types/                         # TypeScript类型定义
│   ├── api.ts                     # API接口类型
│   ├── product.ts                 # 产品数据类型
│   ├── search.ts                  # 搜索相关类型
│   └── user.ts                    # 用户相关类型
├── utils/                         # 工具函数
│   ├── validation.ts              # 验证工具
│   ├── format.ts                  # 格式化工具
│   └── constants.ts               # 常量定义
├── package.json                   # 包配置
└── tsconfig.json                  # TypeScript配置
```

---

## AI模板结构 (templates/gemini/)

Gemini API的提示词模板，支持多语言和功能定制。

```
templates/gemini/
├── search/                        # 搜索相关模板
│   ├── query-understanding.txt     # 查询理解模板
│   ├── intent-extraction.txt       # 意图提取模板
│   └── result-formatting.txt       # 结果格式化模板
├── product/                       # 产品相关模板
│   ├── description-generation.txt  # 描述生成模板
│   ├── feature-extraction.txt      # 特性提取模板
│   └── comparison.txt              # 产品比较模板
├── recommendation/                # 推荐相关模板
│   ├── user-profiling.txt          # 用户画像模板
│   ├── product-matching.txt        # 产品匹配模板
│   └── personalization.txt         # 个性化推荐模板
└── config/                        # 模板配置
    ├── temperature.json            # 温度参数配置
    └── max-tokens.json             # 最大Token配置
```

---

## 脚本结构 (scripts/)

开发、构建、部署相关的自动化脚本。

```
scripts/
├── dev.sh                         # 开发环境启动脚本
├── setup.sh                       # 项目初始化脚本
├── build.sh                       # 构建脚本
├── test.sh                        # 测试运行脚本
├── deploy.sh                      # 部署脚本
└── utils/                         # 脚本工具
    ├── check-env.sh               # 环境检查工具
    └── cleanup.sh                 # 清理工具
```

---

## 文件存储结构 (uploads/)

本地文件存储，支持图片、日志和临时文件。

```
uploads/
├── images/                        # 产品图片存储
│   ├── products/                  # 产品图片
│   │   ├── original/              # 原始图片
│   │   ├── thumbnails/            # 缩略图
│   │   └── processed/             # 处理后图片
│   └── uploads/                   # 用户上传图片
├── logs/                          # 日志文件存储
│   ├── api/                       # API服务日志
│   ├── gateway/                   # 网关日志
│   └── application/               # 应用日志
└── temp/                          # 临时文件存储
    ├── uploads/                   # 上传临时文件
    └── cache/                     # 缓存文件
```

---

## 配置文件规范

### 根目录配置文件

#### package.json (工作区配置)
```json
{
  "name": "ai-ecommerce",
  "version": "1.0.0",
  "private": true,
  "workspaces": [
    "apps/web",
    "packages/shared"
  ],
  "scripts": {
    "dev": "concurrently \"npm run dev:web\" \"npm run dev:api\"",
    "dev:web": "cd apps/web && npm run dev",
    "dev:api": "cd apps/api/gateway && uv run python main.py",
    "build": "npm run build:web",
    "build:web": "cd apps/web && npm run build",
    "test": "npm run test:web && npm run test:api",
    "test:web": "cd apps/web && npm test",
    "test:api": "cd apps/api && pytest"
  }
}
```

#### pyproject.toml (Python项目配置)
```toml
[project]
name = "ai-ecommerce-api"
version = "1.0.0"
description = "AI Ecommerce Backend API"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn>=0.24.0",
    "sqlalchemy>=2.0.0",
    "pydantic>=2.0.0",
    "structlog>=23.0.0",
    "openai>=1.0.0",
    "python-multipart>=0.0.6"
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-asyncio>=0.21.0",
    "black>=23.0.0",
    "ruff>=0.1.0"
]

[tool.black]
line-length = 88

[tool.ruff]
line-length = 88
select = ["E", "F", "W", "I"]
```

#### .env.example (环境变量模板)
```bash
# LLM API配置
LLM_BASE_URL=https://openrouter.ai/api
LLM_API_KEY=your_openrouter_api_key
LLM_MODEL=google/gemini-2.5-flash

# 数据库配置
DATABASE_URL=sqlite:///./ecommerce.db

# JWT配置
SECRET_KEY=your_secret_key
JWT_ALGORITHM=HS256

# 前端配置
NEXT_PUBLIC_API_URL=http://localhost:9000
NEXT_PUBLIC_APP_URL=http://localhost:8000

# 文件上传配置
MAX_FILE_SIZE=10485760  # 10MB
UPLOAD_PATH=./uploads

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=./logs/application.log
```

---

## 命名约定

### 文件和目录命名
- **Python文件**: `snake_case.py`
- **JavaScript/TypeScript文件**: `kebab-case.js/.ts/.tsx`
- **React组件文件**: `PascalCase.jsx/.tsx`
- **测试文件**: `test_*.py` 或 `*.test.js`
- **目录名**: `kebab-case` 或 `snake_case`

### 变量和函数命名
- **Python**: `snake_case`
- **JavaScript**: `camelCase`
- **React组件**: `PascalCase`
- **常量**: `UPPER_SNAKE_CASE`

### 路由和API命名
- **API路由**: `/api/v1/resource-name`
- **页面路由**: `/resource-name` 或 `/resource-name/[id]`
- **查询参数**: `camelCase`
- **JSON字段**: `snake_case` (后端) / `camelCase` (前端)

---

## 开发工作流

### 本地开发启动
1. **设置Python虚拟环境**: `uv venv`
2. **激活虚拟环境**: `source .venv/bin/activate`
3. **安装依赖**: `uv pip install -e .`
4. **启动开发服务器**: `./scripts/dev.sh`

### 代码提交流程
1. **代码格式化**: `black .` 和 `ruff check . --fix`
2. **运行测试**: `npm run test`
3. **Git提交**: `git add . && git commit -m "feat: add feature"`

### 部署流程
1. **构建应用**: `npm run build`
2. **运行部署脚本**: `./scripts/deploy.sh`
3. **验证部署**: 检查服务状态和健康检查端点

---

这个源码树结构为AI电商平台提供了清晰的组织架构，支持微服务开发、代码共享和自动化部署。
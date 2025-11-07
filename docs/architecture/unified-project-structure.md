# Unified Project Structure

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

## 根配置文件

### package.json (根目录)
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

### .env.example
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

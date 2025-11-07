# 编码标准和开发规范

**版本**: v1.0
**创建日期**: 2025-10-27
**状态**: 已实施

---

## Python 开发标准

### 代码风格
- **PEP 8**: 严格遵循Python PEP 8代码风格
- **Line Length**: 最大88字符 (Black格式化器标准)
- **Imports**: 按类型分组 (标准库 → 第三方 → 本地导入)
- **命名约定**:
  - 变量和函数: `snake_case`
  - 类名: `PascalCase`
  - 常量: `UPPER_SNAKE_CASE`
  - 私有成员: `_leading_underscore`

### 类型注解
- **强制要求**: 所有公共函数必须有类型注解
- **格式**: 使用Python 3.8+的 `typing` 模块
- **返回类型**: 明确指定函数返回类型

### 文档字符串
- **格式**: Google风格的docstring
- **要求**: 所有公共函数和类必须有docstring
- **内容**: 描述参数、返回值和异常

### 包管理 (UV)
- **包管理器**: 使用uv作为Python包管理器
- **虚拟环境**: 每个项目使用独立的虚拟环境
- **依赖文件**: 使用 `pyproject.toml` 管理项目依赖
- **开发环境**: 使用 `uv pip install -e .` 安装开发依赖

---

## JavaScript 开发标准

### 代码风格
- **ESLint**: 使用ESLint + Prettier配置
- **Line Length**: 最大100字符
- **命名约定**:
  - 变量和函数: `camelCase`
  - 常量: `UPPER_SNAKE_CASE`
  - 组件: `PascalCase`
  - 文件名: `kebab-case`

### TypeScript使用
- **简化使用**: 专注API数据模型类型定义
- **严格模式**: 启用TypeScript严格模式
- **避免复杂类型**: 保持类型定义简单明了

### React组件标准
- **函数组件**: 优先使用函数组件和Hooks
- **Props类型**: 所有组件必须有明确的Props类型定义
- **状态管理**: 使用Zustand进行状态管理

---

## Git工作流

### 提交信息
- **格式**: `type(scope): description`
- **类型**:
  - `feat`: 新功能
  - `fix`: 错误修复
  - `docs`: 文档更新
  - `style`: 代码格式
  - `refactor`: 重构
  - `test`: 测试
  - `chore`: 构建过程或辅助工具变动

### 分支策略
- **主分支**: `master` (生产环境)
- **开发分支**: `develop` (开发环境)
- **功能分支**: `feature/story-{编号}`

---

## 项目结构规范

### 目录组织
```
ai-ecommerce/
├── apps/
│   ├── web/          # Next.js前端应用
│   └── api/          # FastAPI后端服务
├── packages/         # 共享包
├── templates/        # AI提示词模板
├── uploads/          # 本地文件存储
└── scripts/          # 构建/部署脚本
```

### 文件命名
- **Python文件**: `snake_case.py`
- **JavaScript文件**: `kebab-case.js/.ts/.tsx`
- **组件文件**: `PascalCase.jsx/.tsx`
- **测试文件**: `test_*.py` 或 `*.test.js`

---

## 代码审查标准

### 审查清单
- [ ] 代码符合项目编码标准
- [ ] 函数有适当的类型注解和文档
- [ ] 包含必要的错误处理
- [ ] 包含适当的单元测试
- [ ] 没有硬编码的配置值
- [ ] API端点有适当的验证

### 测试要求
- **覆盖率**: 核心业务逻辑≥80%
- **测试类型**: 单元测试 + 集成测试
- **测试框架**: pytest (Python) + Jest (JavaScript)

---

## 安全标准

### 敏感信息
- **API密钥**: 必须使用环境变量
- **数据库连接**: 不硬编码连接字符串
- **日志**: 不记录敏感用户信息

### 输入验证
- **API输入**: 所有API输入必须验证
- **SQL注入**: 使用参数化查询
- **XSS防护**: 前端输入必须转义

---

## 性能标准

### Python性能
- **异步操作**: 使用FastAPI的异步特性
- **数据库查询**: 避免N+1查询问题
- **缓存策略**: 使用适当的缓存机制

### 前端性能
- **代码分割**: 使用Next.js的动态导入
- **图片优化**: 使用Next.js的Image组件
- **Bundle大小**: 定期检查和优化

---

## 部署和运维

### 环境变量
- **配置文件**: 使用 `.env.example` 作为模板
- **必需变量**: 所有环境变量在 `.env.example` 中定义
- **验证**: 应用启动时验证必需环境变量

### 日志记录
- **结构化日志**: 使用structlog进行Python日志记录
- **日志级别**: 适当使用DEBUG, INFO, WARN, ERROR
- **请求追踪**: 包含请求ID进行日志追踪

---

**实施说明**: 这些标准立即生效，所有新代码必须遵循这些规范。
# Tech Stack

这是整个项目的确定技术选择，所有开发必须使用这些确切的版本和技术。本表格是技术决策的单一真实来源。

## Technology Stack Table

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

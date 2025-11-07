# 产品页面问答功能开发计划

## 📋 功能概述
为产品页面添加"Ask a Question"按钮，实现基于产品规格和评论的AI问答功能，支持与Gemini API集成、答案来源引用和交互日志记录。

## 🔍 现状分析
**已有基础：**
- ✅ 产品页面完整 (`apps/web/src/app/products/[id]/page.tsx`)
- ✅ 数据库支持产品和评论数据 (`products`, `product_reviews` 表)
- ✅ Service2 QA服务已实现 (`apps/api/service2/`)
- ✅ Gemini API集成和模板系统就绪
- ✅ API交互日志表 (`api_interaction_logs`) 已存在

**需要开发：**
- ❌ 前端问答界面组件
- ❌ 产品页面集成问答功能
- ❌ 完善的答案来源引用机制

## 🚀 开发计划

### Phase 1: 后端API优化和测试
1. **测试现有Service2 QA功能**
   - 验证 `/api/v1/service2/products/{product_id}/qa` 端点
   - 测试Gemini API集成和模板系统
   - 确认产品数据和评论数据获取正常

2. **增强答案来源引用功能**
   - 完善现有sources字段，支持更详细的引用信息
   - 添加具体规格引用和评论摘录功能

### Phase 2: 前端问答界面开发
1. **创建问答组件**
   - `ProductQA.tsx` - 主要问答界面
   - `QuestionInput.tsx` - 问题输入组件
   - `AnswerDisplay.tsx` - 答案显示组件
   - `SourceCitation.tsx` - 来源引用组件

2. **实现交互流程**
   - "Ask a Question"按钮和弹窗界面
   - 问题提交和加载状态
   - 答案展示和来源引用
   - 跟进提问支持

### Phase 3: 产品页面集成
1. **集成问答功能到产品页面**
   - 添加"Ask a Question"按钮到产品页面
   - 集成问答弹窗组件
   - 确保与现有UI设计一致

2. **API客户端实现**
   - 扩展 `product-service.ts` 支持QA功能
   - 实现问答API调用逻辑

### Phase 4: 日志记录和测试
1. **完善交互日志**
   - 确保问答交互记录到 `api_interaction_logs` 表
   - 添加产品洞察相关的日志字段

2. **端到端测试**
   - 测试完整的问答流程
   - 验证错误处理和边缘情况
   - 性能优化和用户体验调整

## 📂 文件结构规划

### 前端文件
```
apps/web/src/components/features/
├── product-qa/
│   ├── ProductQA.tsx          # 主问答组件
│   ├── QuestionInput.tsx      # 问题输入
│   ├── AnswerDisplay.tsx      # 答案显示
│   └── SourceCitation.tsx     # 来源引用

apps/web/src/services/
└── product-service.ts         # 扩展QA API调用
```

### API端点
- `POST /api/v1/service2/products/{product_id}/qa` - 已存在，需测试
- `GET /api/v1/service2/products/{product_id}/qa-data` - 已存在，需验证

## 🎯 验收标准
1. ✅ 用户点击"Ask a Question"按钮打开问答界面
2. ✅ 输入问题获得基于产品数据的AI回答
3. ✅ 答案显示来源引用（规格/评论）
4. ✅ 交互记录到数据库日志
5. ✅ 支持跟进提问
6. ✅ 错误处理和加载状态完善
7. ✅ UI设计与现有页面风格一致

## ⏱️ 预估时间
- Phase 1: 后端测试和优化 (2小时)
- Phase 2: 前端组件开发 (3小时)
- Phase 3: 产品页面集成 (1.5小时)
- Phase 4: 测试和日志 (1.5小时)
- **总计: 8小时**

## 📝 实现细节

### 用户故事场景
**Main Success Scenario:**
1. Consumer clicks "Ask a Question" button on product page
2. Consumer types: "Is this camera waterproof for underwater photography?"
3. Service Agent retrieves product specs, description, and reviews
4. Service Agent sends question + context to Gemini API
5. Gemini API analyzes data and synthesizes answer
6. System displays answer with source citations (specs/reviews)
7. Consumer reads answer and optionally asks follow-up

**Preconditions:**
- Consumer is viewing a product page
- Product specifications and reviews are available
- User session is active

**Postconditions:**
- Question is answered with supporting evidence
- Interaction is logged for product insights
- Consumer can ask follow-up questions

### 技术架构
- **前端**: Next.js + TypeScript + Tailwind CSS
- **后端**: FastAPI Service2 + Gemini API
- **数据库**: SQLite (products, product_reviews, api_interaction_logs)
- **AI集成**: Gemini 2.5 Flash via templates

### API数据流
1. 前端发送问题到 `/api/v1/service2/products/{product_id}/qa`
2. Service2获取产品数据和评论
3. 使用Gemini模板生成回答
4. 返回包含答案、来源引用、置信度的响应
5. 记录交互到api_interaction_logs表

这个计划基于现有代码基础，充分利用已有的Service2 QA服务和数据库结构，实现高效的产品问答功能。
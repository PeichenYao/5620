# Core Workflows

使用序列图展示关键系统工作流程，说明用户操作如何触发系统内部的交互：

## Workflow 1: 自然语言产品搜索流程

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

## Workflow 2: 产品问答流程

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

## Workflow 3: 视觉搜索流程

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

## Workflow 4: 个性化推荐流程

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

## Workflow 5: 客服机器人对话流程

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

## Workflow 6: 投诉分析流程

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

## Workflow 7: 内容生成流程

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

## Workflow 8: 价格智能分析流程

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

## Workflow 9: 需求预测流程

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

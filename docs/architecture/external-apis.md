# External APIs

基于PRD要求和组件设计，定义系统集成的外部API服务：

## OpenRouter API - Gemini 2.5 Flash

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

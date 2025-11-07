# 相关性排序服务使用示例

本文档提供了相关性排序服务的详细使用示例，包括API调用、参数说明和响应格式。

## 概述

相关性排序服务基于Gemini API对产品列表进行智能排序，根据用户查询意图计算每个产品的相关性评分（0-1之间），并按评分降序返回结果。

## API端点

### 主要端点

- `POST /api/v1/service1/relevance-ranking/` - 产品相关性排序
- `GET /api/v1/service1/relevance-ranking/statistics` - 获取统计信息
- `GET /api/v1/service1/relevance-ranking/health` - 健康检查
- `POST /api/v1/service1/relevance-ranking/test` - 测试排序功能
- `DELETE /api/v1/service1/relevance-ranking/cache` - 清空缓存

## 基本使用示例

### 1. 简单排序请求

```bash
curl -X POST "http://localhost:9001/api/v1/service1/relevance-ranking/" \
  -H "Content-Type: application/json" \
  -d '{
    "original_query": "防水15寸MacBook笔记本包50美元以下",
    "extracted_entities": {
      "product_type": "laptop bag",
      "size": "15-inch",
      "features": ["waterproof"],
      "max_price": 50.0
    },
    "products": [
      {
        "id": 123,
        "name": "Waterproof 15-inch Laptop Bag",
        "description": "Durable waterproof laptop bag with leather finish",
        "price": 45.99,
        "category": "laptop bags",
        "rating": 4.5,
        "rating_count": 127,
        "in_stock": true,
        "is_active": true,
        "created_at": "2025-01-15T10:30:00Z",
        "updated_at": "2025-01-20T14:20:00Z"
      },
      {
        "id": 124,
        "name": "Business Briefcase",
        "description": "Professional leather briefcase",
        "price": 89.99,
        "category": "briefcases",
        "rating": 4.2,
        "rating_count": 89,
        "in_stock": true,
        "is_active": true,
        "created_at": "2025-01-15T10:30:00Z",
        "updated_at": "2025-01-20T14:20:00Z"
      }
    ],
    "request_id": "req-001",
    "session_id": "session-123",
    "user_id": "user-456"
  }'
```

### 2. 响应示例

```json
{
  "request_id": "req-001",
  "status": "success",
  "ranked_products": [
    {
      "product_id": 123,
      "relevance_score": 0.95,
      "reasoning": "产品完全符合用户要求：防水功能、15寸尺寸、价格45.99美元低于50美元限制"
    },
    {
      "product_id": 124,
      "relevance_score": 0.35,
      "reasoning": "产品价格（89.99美元）超出用户预算，且不是专门的笔记本包"
    }
  ],
  "ranking_metadata": {
    "search_strategy": "基于实体提取的精确匹配，结合语义分析和价格筛选",
    "key_factors": ["防水功能", "15寸尺寸", "价格范围", "产品类型匹配"],
    "processing_time_ms": 850,
    "cache_hit": false,
    "api_call_count": 1,
    "original_product_count": 2,
    "ranked_product_count": 2
  },
  "timestamp": 1698398400.0,
  "cache_info": {
    "cache_key": "abc123def456",
    "cache_hit": false,
    "cache_ttl_seconds": 600
  },
  "performance_metrics": {
    "api_response_time_ms": 650,
    "cache_lookup_time_ms": 5,
    "total_processing_time_ms": 850
  }
}
```

## Python 客户端示例

### 1. 使用 HTTP 客户端

```python
import requests
import json

def rank_products(query, entities, products):
    """调用相关性排序API"""
    url = "http://localhost:9001/api/v1/service1/relevance-ranking/"

    payload = {
        "original_query": query,
        "extracted_entities": entities,
        "products": products,
        "request_id": f"req-{int(time.time())}",
        "session_id": "demo-session",
        "user_id": "demo-user"
    }

    response = requests.post(url, json=payload)

    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"API call failed: {response.status_code} - {response.text}")

# 使用示例
query = "防水15寸MacBook笔记本包50美元以下"
entities = {
    "product_type": "laptop bag",
    "size": "15-inch",
    "features": ["waterproof"],
    "max_price": 50.0
}

products = [
    {
        "id": 123,
        "name": "Waterproof 15-inch Laptop Bag",
        "description": "Durable waterproof laptop bag",
        "price": 45.99,
        "category": "laptop bags",
        "rating": 4.5,
        "rating_count": 127,
        "in_stock": True,
        "is_active": True,
        "created_at": "2025-01-15T10:30:00Z",
        "updated_at": "2025-01-20T14:20:00Z"
    }
]

result = rank_products(query, entities, products)
print(f"排序状态: {result['status']}")
print(f"排序产品数: {len(result['ranked_products'])}")

for product in result['ranked_products']:
    print(f"产品ID: {product['product_id']}")
    print(f"相关性评分: {product['relevance_score']}")
    print(f"排序理由: {product['reasoning']}")
    print("---")
```

### 2. 使用 Async HTTP 客户端

```python
import aiohttp
import asyncio
import json

async def async_rank_products(query, entities, products):
    """异步调用相关性排序API"""
    url = "http://localhost:9001/api/v1/service1/relevance-ranking/"

    payload = {
        "original_query": query,
        "extracted_entities": entities,
        "products": products,
        "request_id": f"async-req-{int(time.time())}"
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=payload) as response:
            if response.status == 200:
                return await response.json()
            else:
                raise Exception(f"API call failed: {response.status} - {await response.text()}")

# 使用示例
async def main():
    query = "轻便商务笔记本包"
    entities = {
        "product_type": "laptop bag",
        "target_usage": "business",
        "max_price": 80.0
    }

    products = [
        {
            "id": 201,
            "name": "Business Laptop Bag",
            "description": "Lightweight business laptop bag",
            "price": 65.99,
            "category": "laptop bags",
            "rating": 4.3,
            "rating_count": 95,
            "in_stock": True,
            "is_active": True,
            "created_at": "2025-01-15T10:30:00Z",
            "updated_at": "2025-01-20T14:20:00Z"
        }
    ]

    result = await async_rank_products(query, entities, products)
    print(f"处理时间: {result['ranking_metadata']['processing_time_ms']}ms")
    print(f"缓存命中: {result['ranking_metadata']['cache_hit']}")

    return result

# 运行异步示例
# result = asyncio.run(main())
```

## 高级使用场景

### 1. 强制刷新缓存

```python
payload = {
    "original_query": "最新款手机保护壳",
    "extracted_entities": {
        "product_type": "phone case",
        "features": ["latest model"]
    },
    "products": products,
    "force_refresh": True,  # 强制刷新缓存
    "max_results": 10       # 限制返回结果数
}
```

### 2. 批量排序请求

```python
async def batch_rank_products(requests):
    """批量处理排序请求"""
    tasks = []

    for req_data in requests:
        task = async_rank_products(
            req_data['query'],
            req_data['entities'],
            req_data['products']
        )
        tasks.append(task)

    results = await asyncio.gather(*tasks)
    return results

# 批量请求示例
batch_requests = [
    {
        "query": "防水运动手表",
        "entities": {"product_type": "watch", "features": ["waterproof", "sport"]},
        "products": sport_products
    },
    {
        "query": "蓝牙耳机降噪",
        "entities": {"product_type": "headphones", "features": ["bluetooth", "noise-cancelling"]},
        "products": audio_products
    }
]

# batch_results = await batch_rank_products(batch_requests)
```

### 3. 处理降级场景

```python
def handle_ranking_response(response):
    """处理排序响应，包括降级场景"""

    if response['status'] == 'success':
        print("排序成功")

    elif response['status'] == 'partial_success':
        print("API失败，使用降级排序")
        print(f"降级原因: {response['error_message']}")

    elif response['status'] == 'error':
        print("排序完全失败")
        print(f"错误信息: {response['error_message']}")
        return None

    # 处理排序结果
    ranked_products = response['ranked_products']

    if not ranked_products:
        print("没有排序结果")
        return []

    # 按相关性评分过滤
    min_score = 0.5
    filtered_products = [
        p for p in ranked_products
        if p['relevance_score'] >= min_score
    ]

    print(f"原始结果: {len(ranked_products)}")
    print(f"过滤后结果: {len(filtered_products)}")

    return filtered_products

# 使用示例
# result = rank_products(query, entities, products)
# filtered_result = handle_ranking_response(result)
```

## 监控和管理

### 1. 获取统计信息

```bash
curl -X GET "http://localhost:9001/api/v1/service1/relevance-ranking/statistics"
```

响应示例：
```json
{
  "total_rankings": 1000,
  "successful_rankings": 920,
  "failed_rankings": 50,
  "partial_rankings": 30,
  "cache_hits": 600,
  "cache_misses": 400,
  "cache_hit_rate": 0.6,
  "avg_processing_time_ms": 850.5,
  "min_processing_time_ms": 200,
  "max_processing_time_ms": 2500,
  "total_api_calls": 750,
  "avg_api_response_time_ms": 650.2,
  "last_ranking_time": "2025-01-20T15:30:00Z",
  "ranking_period_start": "2025-01-01T00:00:00Z"
}
```

### 2. 健康检查

```bash
curl -X GET "http://localhost:9001/api/v1/service1/relevance-ranking/health"
```

### 3. 测试排序功能

```bash
curl -X POST "http://localhost:9001/api/v1/service1/relevance-ranking/test"
```

### 4. 清空缓存

```bash
curl -X DELETE "http://localhost:9001/api/v1/service1/relevance-ranking/cache"
```

## 错误处理

### 常见错误代码

- `INVALID_REQUEST` - 请求格式错误
- `GEMINI_API_ERROR` - Gemini API调用失败
- `JSON_PARSE_ERROR` - API响应解析失败
- `TEMPLATE_NOT_FOUND` - 模板不存在
- `CACHE_ERROR` - 缓存错误

### 错误处理示例

```python
def safe_rank_products(query, entities, products, max_retries=3):
    """安全的排序调用，包含重试机制"""

    for attempt in range(max_retries):
        try:
            result = rank_products(query, entities, products)

            if result['status'] == 'success':
                return result
            elif result['status'] == 'partial_success':
                # 降级成功，记录警告但返回结果
                print(f"警告: {result['error_message']}")
                return result
            else:
                # 完全失败，准备重试
                print(f"排序失败 (尝试 {attempt + 1}/{max_retries}): {result['error_message']}")

        except Exception as e:
            print(f"API调用异常 (尝试 {attempt + 1}/{max_retries}): {str(e)}")

        if attempt < max_retries - 1:
            time.sleep(2 ** attempt)  # 指数退避

    raise Exception(f"排序失败，已重试 {max_retries} 次")

# 使用示例
try:
    result = safe_rank_products(query, entities, products)
    print("排序成功完成")
except Exception as e:
    print(f"排序最终失败: {str(e)}")
```

## 性能优化建议

### 1. 缓存策略

- 对于相同的查询和产品列表，利用缓存避免重复API调用
- 合理设置缓存TTL（默认10分钟）
- 在数据更新后及时清空相关缓存

### 2. 批量处理

- 对于大量产品，考虑使用`max_results`参数限制返回数量
- 批量处理多个请求时使用异步并发

### 3. 降级策略

- 实现客户端降级逻辑，当API不可用时使用本地排序
- 监控API成功率，及时调整降级阈值

### 4. 监控指标

- 监控API响应时间和成功率
- 跟踪缓存命中率
- 关注降级使用频率

## 与其他服务的集成

### 与数据库查询服务集成

```python
async def full_search_pipeline(user_query):
    """完整的搜索管道：实体提取 -> 数据库查询 -> 相关性排序"""

    # 1. 实体提取
    entities = await extract_entities(user_query)

    # 2. 数据库查询
    db_result = await query_database(entities)
    products = db_result['products']

    if not products:
        return {"status": "no_results", "products": []}

    # 3. 相关性排序
    ranking_request = {
        "original_query": user_query,
        "extracted_entities": entities,
        "products": products,
        "request_id": f"full-search-{int(time.time())}"
    }

    ranking_result = await async_rank_products(
        ranking_request['original_query'],
        ranking_request['extracted_entities'],
        ranking_request['products']
    )

    return {
        "status": "success",
        "query": user_query,
        "entities": entities,
        "total_found": len(products),
        "ranked_products": ranking_result['ranked_products'],
        "search_metadata": {
            "db_query_time": db_result['query_time_ms'],
            "ranking_time": ranking_result['ranking_metadata']['processing_time_ms'],
            "total_time": db_result['query_time_ms'] + ranking_result['ranking_metadata']['processing_time_ms']
        }
    }

# 使用示例
# result = await full_search_pipeline("防水15寸笔记本包50美元以下")
```

这样就完成了 Story 1.8 的全部实施工作！
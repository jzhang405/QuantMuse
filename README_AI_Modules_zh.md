# 交易系统 AI 模块

本文档描述了已添加到交易系统中的 AI 模块，包括 LLM 市场情感分析、智能 API 管理和向量数据库功能。

## 概述

AI 模块提供以下高级功能：
- **市场情感分析**：使用 LLM 分析新闻和社交媒体情感
- **智能 API 管理**：外部 API 的速率限制、缓存和监控
- **向量数据库**：文档存储和语义搜索功能
- **数据持久化**：所有 AI 生成数据的数据库和文件存储

## 模块结构

```
data_service/
├── ai/                          # AI 和情感分析
│   ├── __init__.py
│   ├── sentiment_analyzer.py    # LLM 情感分析
│   ├── news_processor.py        # 新闻收集和处理
│   └── social_media_monitor.py  # 社交媒体监控
├── api/                         # API 管理
│   ├── __init__.py
│   ├── api_manager.py           # 智能 API 管理
│   ├── api_documentation.py     # API 文档生成
│   ├── api_testing.py           # 自动化 API 测试
│   └── api_gateway.py           # API 网关功能
├── vector_db/                   # 向量数据库
│   ├── __init__.py
│   ├── vector_store.py          # 向量数据库操作
│   ├── embedding_manager.py     # 向量嵌入生成和管理
│   ├── search_engine.py         # 语义搜索功能
│   └── document_processor.py    # 文档处理和索引
└── storage/                     # 数据持久化
    ├── __init__.py
    ├── database_manager.py      # 数据库操作
    ├── file_storage.py          # 文件存储操作
    └── cache_manager.py         # Redis 缓存
```

## 安装

### 基本安装
```bash
pip install -e .
```

### 包含 AI 依赖
```bash
pip install -e .[ai]
```

### 包含可视化依赖
```bash
pip install -e .[visualization]
```

### 所有依赖
```bash
pip install -e .[ai,visualization,test]
```

## 使用示例

### 1. 市场情感分析

```python
from data_service.ai import SentimentAnalyzer, NewsProcessor
from data_service.storage import DatabaseManager

# 初始化组件
sentiment_analyzer = SentimentAnalyzer(openai_api_key="your-api-key")
news_processor = NewsProcessor()
db_manager = DatabaseManager()

# 获取新闻
symbols = ['BTC', 'ETH', 'AAPL']
news_items = news_processor.fetch_all_news(symbols, days_back=7)

# 分析情感
sentiment_results = []
for news_item in news_items:
    sentiment = sentiment_analyzer.analyze_text_sentiment(
        news_item.title + " " + news_item.content,
        news_item.symbol
    )
    sentiment_results.append(sentiment)

# 计算市场情感
market_sentiment = sentiment_analyzer.calculate_market_sentiment(sentiment_results)

# 生成交易信号
signal = sentiment_analyzer.generate_sentiment_signal(market_sentiment)
print(f"交易信号: {signal}")
```

### 2. 社交媒体监控

```python
from data_service.ai import SocialMediaMonitor

# 初始化社交媒体监控器
social_monitor = SocialMediaMonitor()

# 获取社交媒体帖子
symbols = ['BTC', 'ETH']
social_posts = social_monitor.fetch_all_social_posts(symbols)

# 按参与度过滤
high_engagement_posts = social_monitor.filter_posts_by_engagement(
    social_posts, min_engagement=10
)

# 计算社交指标
social_metrics = social_monitor.calculate_social_metrics(social_posts)
print(f"社交指标: {social_metrics}")
```

### 3. 智能 API 管理

```python
from data_service.api import APIManager
from data_service.api.api_manager import APIEndpoint

# 初始化 API 管理器
api_manager = APIManager()

# 注册 API 端点
alpha_vantage_endpoint = APIEndpoint(
    name='alpha_vantage_news',
    url='https://www.alphavantage.co/query',
    method='GET',
    headers={},
    params={'function': 'NEWS_SENTIMENT', 'apikey': 'your-api-key'},
    rate_limit=5  # 每分钟 5 次请求
)

api_manager.register_endpoint('alpha_vantage_news', alpha_vantage_endpoint)

# 发出请求
response = api_manager.make_request('alpha_vantage_news', {
    'tickers': 'BTC'
})

# 获取性能指标
metrics = api_manager.get_performance_metrics()
print(f"API 性能: {metrics}")
```

### 4. 向量数据库

```python
from data_service.vector_db import VectorStore
from data_service.vector_db.embedding_manager import EmbeddingManager
import numpy as np

# 初始化组件
vector_store = VectorStore()
embedding_manager = EmbeddingManager()

# 创建示例文档
document_content = "比特币价格达到历史新高"
embedding = embedding_manager.generate_embedding(document_content)

# 创建向量文档
from data_service.vector_db.vector_store import VectorDocument
document = VectorDocument(
    id='doc1',
    content=document_content,
    metadata={'symbol': 'BTC', 'type': 'news'},
    embedding=embedding,
    timestamp=datetime.now(),
    source='news_api'
)

# 添加到向量存储
vector_store.add_document(document, collection='crypto_news')

# 搜索相似文档
query_embedding = embedding_manager.generate_embedding("加密货币市场")
similar_docs = vector_store.search_similar(
    query_embedding,
    collection='crypto_news',
    top_k=5
)

for doc, similarity in similar_docs:
    print(f"文档: {doc.content}, 相似度: {similarity:.3f}")
```

### 5. 数据持久化

```python
from data_service.storage import DatabaseManager, FileStorage, CacheManager

# 初始化存储组件
db_manager = DatabaseManager()
file_storage = FileStorage()
cache_manager = CacheManager()

# 保存市场数据
import pandas as pd
market_data = pd.DataFrame({
    'timestamp': pd.date_range('2024-01-01', periods=100, freq='H'),
    'open': np.random.randn(100),
    'high': np.random.randn(100),
    'low': np.random.randn(100),
    'close': np.random.randn(100),
    'volume': np.random.randint(1000, 10000, 100)
})

db_manager.save_market_data('BTC', market_data)

# 缓存频繁访问的数据
cache_manager.set('btc_price', 45000, expire=300)  # 5分钟
cached_price = cache_manager.get('btc_price')

# 保存到文件
file_storage.save_market_data_csv('BTC', market_data, '1h')
```

## 配置

### 环境变量

创建包含您的 API 密钥的 `.env` 文件：

```env
# OpenAI API
OPENAI_API_KEY=your-openai-api-key

# Alpha Vantage API
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-key

# News API
NEWS_API_KEY=your-news-api-key

# Twitter API
TWITTER_BEARER_TOKEN=your-twitter-bearer-token

# Redis 配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=your-redis-password

# 数据库配置
DATABASE_URL=sqlite:///trading_data.db
```

### 配置文件

创建 `config.json` 文件：

```json
{
  "ai": {
    "openai_api_key": "your-openai-api-key",
    "use_openai": true,
    "sentiment_cache_duration": 3600
  },
  "api": {
    "rate_limit_default": 60,
    "timeout_default": 30,
    "retry_count_default": 3
  },
  "vector_db": {
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "similarity_threshold": 0.5
  },
  "storage": {
    "cache_enabled": true,
    "cache_duration": 300,
    "backup_enabled": true
  }
}
```

## 运行示例

```bash
# 运行 AI 情感分析示例
python examples/ai_sentiment_analysis.py
```

## 性能考虑

### 1. 速率限制
- 所有 API 调用都进行速率限制以防止超出 API 限制
- 使用缓存减少冗余 API 调用
- 对失败请求实现指数退避

### 2. 内存管理
- 向量嵌入可能消耗大量内存
- 对大型数据集使用批处理
- 对旧缓存数据实现清理

### 3. 成本优化
- 尽可能使用本地模型以降低 API 成本
- 实现智能缓存以最小化 API 调用
- 监控 API 使用情况和成本

## 错误处理

所有模块都包含综合错误处理：

```python
try:
    sentiment = sentiment_analyzer.analyze_text_sentiment(text, symbol)
except Exception as e:
    logger.error(f"情感分析失败: {e}")
    # 退回到本地模型或默认情感
```

## 测试

运行 AI 模块的测试：

```bash
# 运行所有测试
pytest tests/

# 运行特定模块测试
pytest tests/test_sentiment_analyzer.py
pytest tests/test_vector_store.py
pytest tests/test_api_manager.py
```

## 贡献

添加新的 AI 功能时：

1. 遵循现有模块结构
2. 添加综合错误处理
3. 包含用于调试的日志记录
4. 添加单元测试
5. 更新文档
6. 考虑性能影响

## 故障排除

### 常见问题

1. **API 密钥错误**：确保所有 API 密钥在环境变量中正确设置
2. **速率限制**：检查 API 速率限制并相应调整
3. **内存问题**：处理大型数据集时监控内存使用情况
4. **网络错误**：对网络故障实现重试逻辑

### 调试模式

启用调试日志记录：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 未来增强

计划改进：

1. **高级 LLM 集成**：支持更多 LLM 提供商
2. **实时流**：WebSocket 支持实时数据
3. **高级分析**：更复杂的情感分析
4. **机器学习**：与预测 ML 模型的集成
5. **云部署**：支持基于云的向量数据库

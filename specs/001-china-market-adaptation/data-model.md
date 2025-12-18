# Data Model: QuantMuse中国市场适配

**Feature**: 001-china-market-adaptation
**Date**: 2025-12-17
**Based on**: [spec.md](./spec.md) 功能需求 FR-001 到 FR-016

## 核心实体

### 1. 中国市场数据源 (ChinaMarketDataSource)

**描述**: 封装Tushare数据源配置和访问逻辑

**字段**:

- `id`: UUID, 数据源唯一标识
- `name`: string, 数据源名称（如 "Tushare A股"）
- `type`: enum, 数据类型（STOCK_A, STOCK_HK, FUND, FUTURES）
- `api_token`: encrypted string, Tushare API Token
- `base_url`: string, Tushare API基础URL
- `timeout`: int, API调用超时时间（秒）
- `rate_limit`: int, 调用频率限制（次/分钟）
- `is_active`: boolean, 是否激活
- `last_sync_time`: datetime, 最后同步时间
- `data_quality`: enum, 数据质量评级（HIGH, MEDIUM, LOW）

**验证规则**:

- `api_token` 必须符合Tushare Token格式
- `timeout` 必须在1-60秒之间
- `rate_limit` 必须大于0

**关系**:

- 一对多: `ChinaMarketDataSource` → `MarketDataRecord`

### 2. A股交易规则 (AShareTradingRule)

**描述**: 定义A股市场特定交易规则

**字段**:

- `id`: UUID, 规则唯一标识
- `market_type`: enum, 市场类型（MAIN_BOARD, STAR_MARKET, CHINEXT）
- `t_plus_one_enabled`: boolean, 是否启用T+1
- `price_limit_up`: decimal, 涨停幅度（如0.10表示10%）
- `price_limit_down`: decimal, 跌停幅度（如-0.10表示-10%）
- `trading_hours`: json, 交易时段配置
- `suspension_rules`: json, 停牌规则
- `effective_date`: date, 规则生效日期
- `is_default`: boolean, 是否为默认规则

**验证规则**:

- `price_limit_up` 必须为正数
- `price_limit_down` 必须为负数
- `trading_hours` 必须包含上午和下午时段

**关系**:

- 一对一: `AShareTradingRule` → `TradingSession`

### 3. 持仓记录 (PositionRecord)

**描述**: 记录T+1制度下的持仓信息

**字段**:

- `id`: UUID, 持仓记录唯一标识
- `strategy_id`: UUID, 策略ID
- `symbol`: string, 股票代码（如 "000001.SZ"）
- `quantity`: int, 持仓数量
- `avg_price`: decimal, 平均成本价
- `buy_date`: date, 买入日期
- `buy_time`: time, 买入时间
- `can_sell_date`: date, 可卖出日期（T+1计算）
- `current_value`: decimal, 当前市值
- `profit_loss`: decimal, 盈亏金额
- `profit_loss_rate`: decimal, 盈亏比例
- `status`: enum, 状态（HOLDING, SELLABLE, LOCKED）

**验证规则**:

- `quantity` 必须为正整数
- `buy_date` 必须小于等于当前日期
- `can_sell_date` 必须大于 `buy_date`

**状态转换**:

- `HOLDING` → `SELLABLE`: 当当前日期 >= `can_sell_date`
- `HOLDING` → `LOCKED`: 当股票停牌或涨跌停
- `LOCKED` → `SELLABLE`: 当解锁条件满足

### 4. 龙虎榜策略配置 (DragonTigerStrategyConfig)

**描述**: 基于龙虎榜数据的策略配置

**字段**:

- `id`: UUID, 配置唯一标识
- `strategy_name`: string, 策略名称
- `ranking_type`: enum, 榜单类型（PRICE_CHANGE, TURNOVER, VOLUME）
- `top_n`: int, 取前N名
- `min_change_rate`: decimal, 最小涨跌幅要求
- `min_turnover`: decimal, 最小换手率要求
- `holding_period`: int, 持有周期（交易日）
- `stop_loss_rate`: decimal, 止损比例
- `take_profit_rate`: decimal, 止盈比例
- `is_enabled`: boolean, 是否启用

**验证规则**:

- `top_n` 必须在1-100之间
- `min_change_rate` 必须大于0
- `holding_period` 必须大于0

### 5. 融资融券策略配置 (MarginTradingStrategyConfig)

**描述**: 基于融资融券数据的策略配置

**字段**:

- `id`: UUID, 配置唯一标识
- `strategy_name`: string, 策略名称
- `margin_balance_threshold`: decimal, 融资余额阈值
- `short_balance_threshold`: decimal, 融券余额阈值
- `margin_buy_ratio_threshold`: decimal, 融资买入占比阈值
- `short_sell_ratio_threshold`: decimal, 融券卖出占比阈值
- `signal_strength`: enum, 信号强度（STRONG, MEDIUM, WEAK）
- `rebalance_frequency`: enum, 调仓频率（DAILY, WEEKLY, MONTHLY）
- `max_position_ratio`: decimal, 最大持仓比例
- `is_enabled`: boolean, 是否启用

**验证规则**:

- 所有阈值必须在0-1之间
- `max_position_ratio` 必须在0.01-1之间

### 6. 国内AI模型配置 (LocalAIModelConfig)

**描述**: DEEPSEEK和MINIMAX模型配置

**字段**:

- `id`: UUID, 配置唯一标识
- `model_type`: enum, 模型类型（DEEPSEEK, MINIMAX）
- `model_name`: string, 模型名称（如 "deepseek-chat"、"MiniMax-M2" 或 "MiniMax-M2-Stable"）
- `api_key`: encrypted string, API密钥
- `base_url`: string, API基础URL
  - DeepSeek: `https://api.deepseek.com/v1`
  - Minimax:
    - 国内用户: `https://api.minimaxi.com/v1`
    - 国际用户: `https://api.minimax.io/v1`
- `endpoint`: string, API端点（默认 `/chat/completions`，OpenAI兼容格式）
- `max_tokens`: int, 最大token数
- `temperature`: decimal, 温度参数
- `timeout`: int, 超时时间（秒）
- `is_default`: boolean, 是否为默认模型
- `last_used`: datetime, 最后使用时间
- `success_rate`: decimal, 调用成功率

**验证规则**:

- `api_key` 必须符合对应平台格式
- `max_tokens` 必须在1-100000之间
- `temperature` 必须在0-2之间

### 7. 中文本地化配置 (ChineseLocalizationConfig)

**描述**: 界面和文档的中文本地化配置

**字段**:

- `id`: UUID, 配置唯一标识
- `language`: enum, 语言（ZH_CN, ZH_TW）
- `date_format`: string, 日期格式（如 "yyyy-MM-dd"）
- `time_format`: string, 时间格式（如 "HH:mm:ss"）
- `currency_symbol`: string, 货币符号（如 "¥"）
- `number_unit`: enum, 数字单位（TEN_THOUSAND, MILLION, BILLION）
- `decimal_places`: int, 小数位数
- `error_messages`: json, 错误消息映射
- `ui_texts`: json, 界面文本映射
- `is_active`: boolean, 是否激活

**验证规则**:

- `date_format` 必须包含年月日
- `decimal_places` 必须在0-8之间

## 数据关系图

```mermaid
erDiagram
    ChinaMarketDataSource ||--o{ MarketDataRecord : provides
    AShareTradingRule ||--|| TradingSession : defines
    PositionRecord }|--|| Strategy : belongs_to
    DragonTigerStrategyConfig ||--|| Strategy : configures
    MarginTradingStrategyConfig ||--|| Strategy : configures
    LocalAIModelConfig ||--o{ AIAnalysisResult : used_by
    ChineseLocalizationConfig ||--o{ UIComponent : applies_to

    ChinaMarketDataSource {
        uuid id
        string name
        enum type
        encrypted_string api_token
        string base_url
        int timeout
        int rate_limit
        boolean is_active
        datetime last_sync_time
        enum data_quality
    }

    AShareTradingRule {
        uuid id
        enum market_type
        boolean t_plus_one_enabled
        decimal price_limit_up
        decimal price_limit_down
        json trading_hours
        json suspension_rules
        date effective_date
        boolean is_default
    }

    PositionRecord {
        uuid id
        uuid strategy_id
        string symbol
        int quantity
        decimal avg_price
        date buy_date
        time buy_time
        date can_sell_date
        decimal current_value
        decimal profit_loss
        decimal profit_loss_rate
        enum status
    }
```

## 数据治理要求

### 数据质量

1. **来源标注**: 所有市场数据必须标注Tushare来源
2. **时间戳**: 每条数据必须包含获取时间戳
3. **质量评级**: 数据必须进行质量评级（HIGH/MEDIUM/LOW）

### 数据安全

1. **加密存储**: API Token等敏感信息必须加密存储
2. **访问日志**: 所有数据访问必须记录审计日志
3. **数据保留**: 历史数据保留策略符合监管要求

### 数据一致性

1. **交易规则一致性**: 同一市场类型的交易规则必须一致
2. **持仓计算一致性**: T+1计算逻辑必须一致
3. **价格验证一致性**: 涨跌幅验证逻辑必须一致

## 数据扩展策略

### 新增数据

1. 中国市场数据源配置（新增Tushare源）
2. A股交易规则定义
3. 国内AI模型配置（新增DEEPSEEK/MINIMAX）
4. 中文本地化配置

### 修改数据

1. 持仓记录增加T+1相关字段
2. 策略配置增加中国市场特有参数
3. 用户配置增加数据源选择和语言偏好

### 保留数据

1. 境外数据源配置（保持现有功能）
2. 境外AI模型配置（保持现有功能）
3. 英文界面配置（保持多语言支持）

## 性能考虑

### 数据量估算

- 市场数据: 每日约10,000条记录
- 持仓记录: 每用户约100条活跃记录
- 交易规则: 约50条规则
- AI配置: 约10条配置

### 查询优化

1. 持仓记录按用户和策略分区
2. 市场数据按日期和代码建立索引
3. 交易规则缓存到内存
4. AI配置使用本地缓存

### 存储策略

1. 热数据: Redis缓存
2. 温数据: 数据库存储
3. 冷数据: 归档到文件系统

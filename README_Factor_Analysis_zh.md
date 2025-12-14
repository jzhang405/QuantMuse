# 量化因子分析模块

本模块提供量化因子分析的综合工具，包括因子计算、筛选、回测、选股和优化功能。

## 概述

量化因子分析模块由五个主要组件组成：

1. **FactorCalculator** - 计算各种量化因子
2. **FactorScreener** - 基于因子筛选和过滤股票
3. **FactorBacktest** - 回测因子表现
4. **StockSelector** - 实现股票选择策略
5. **FactorOptimizer** - 优化因子权重和参数

## 安装

```bash
pip install -r requirements.txt
```

## 快速开始

```python
from data_service.factors import FactorCalculator, FactorScreener, FactorBacktest

# 初始化组件
factor_calculator = FactorCalculator()
factor_screener = FactorScreener()
factor_backtest = FactorBacktest()

# 计算因子
factors = factor_calculator.calculate_all_factors(symbol, prices, volumes, financial_data)

# 筛选股票
screener = factor_screener.create_momentum_screener()
results = screener.screen_stocks(factor_data)

# 回测因子
backtest_result = factor_backtest.run_factor_backtest(factor_data, price_data)
```

## 组件

### 1. FactorCalculator

从市场数据计算各种量化因子。

#### 支持的因子类别

- **动量因子**
  - 价格动量（20日、60日、252日）
  - 成交量动量
  - 相对市场强度

- **价值因子**
  - 市盈率（P/E）
  - 市净率（P/B）
  - 市销率（P/S）
  - 股息收益率
  - 企业价值倍数（EV/EBITDA）

- **质量因子**
  - 净资产收益率（ROE）
  - 总资产收益率（ROA）
  - 负债股权比
  - 流动比率
  - 毛利率
  - 营业利润率

- **规模因子**
  - 市值
  - 企业价值

- **波动率因子**
  - 价格波动率
  - 贝塔系数
  - 夏普比率
  - 最大回撤
  - 风险价值（VaR）

- **技术因子**
  - 相对强弱指数（RSI）
  - MACD
  - 移动平均线
  - 布林带

#### 使用方法

```python
from data_service.factors import FactorCalculator

calculator = FactorCalculator()

# 计算动量因子
momentum_factors = calculator.calculate_price_momentum(prices, periods=[20, 60, 252])

# 计算价值因子
value_factors = calculator.calculate_value_factors(financial_data)

# 计算所有因子
all_factors = calculator.calculate_all_factors(
    symbol, prices, volumes, financial_data, market_data
)
```

### 2. FactorScreener

基于因子标准筛选和过滤股票。

#### 预构建筛选器

- **价值筛选器**
  - 低市盈率
  - 低市净率
  - 高股息收益率

- **动量筛选器**
  - 高价格动量
  - 高成交量动量
  - RSI 处于最优范围

- **质量筛选器**
  - 高净资产收益率
  - 低负债股权比
  - 高流动比率

- **多因子筛选器**
  - 结合多个因子并设定权重

#### 使用方法

```python
from data_service.factors import FactorScreener

screener = FactorScreener()

# 创建价值筛选器
value_screener = screener.create_value_screener(
    max_pe=20.0, max_pb=3.0, min_dividend_yield=2.0
)

# 创建动量筛选器
momentum_screener = screener.create_momentum_screener(
    min_momentum=10.0, min_volume_momentum=5.0
)

# 筛选股票
results = screener.screen_stocks(factor_data)

# 添加自定义过滤器
screener.add_market_cap_filter(min_market_cap=1000000000)  # 10亿美元
screener.add_volatility_filter(max_volatility=30.0)
```

### 3. FactorBacktest

回测因子表现并计算指标。

#### 绩效指标

- **收益指标**
  - 总收益
  - 年化收益
  - 夏普比率
  - 胜率
  - 最大回撤

- **信息系数（IC）**
  - IC 均值和标准差
  - IC 信息比率
  - 排名 IC 指标

#### 使用方法

```python
from data_service.factors import FactorBacktest

backtest = FactorBacktest()

# 运行单因子回测
result = backtest.run_factor_backtest(
    factor_data, price_data, rebalance_frequency='monthly'
)

# 运行多因子回测
factor_weights = {'momentum': 0.6, 'value': 0.4}
result = backtest.run_multi_factor_backtest(
    factor_data, price_data, factor_weights
)

# 生成绩效报告
report = backtest.generate_performance_report(result)
print(report)

# 绘制表现图表
backtest.plot_factor_performance(result, "factor_performance.png")
```

### 4. StockSelector

实现各种股票选择策略。

#### 选择方法

- **前 N 名选择**
  - 按因子值选择前 N 只股票

- **等权重选择**
  - 所选股票权重相等

- **因子加权选择**
  - 权重与因子值成比例

- **风险平价选择**
  - 等风险贡献

#### 使用方法

```python
from data_service.factors import StockSelector

selector = StockSelector(max_positions=50)

# 选择前 N 只股票
result = selector.select_stocks(
    factor_data, price_data,
    selection_method='top_n',
    n=20,
    factor_name='momentum_20d'
)

# 更新投资组合
portfolio_update = selector.update_portfolio(result, current_prices)

# 获取投资组合指标
metrics = selector.calculate_portfolio_metrics(price_data)
```

### 5. FactorOptimizer

优化因子权重和参数。

#### 优化方法

- **Scipy 优化**
  - 使用 SLSQP 方法进行约束优化

- **遗传算法**
  - 使用差分进化进行全局优化

- **网格搜索**
  - 在参数网格上进行穷举搜索

- **交叉验证**
  - 时间序列交叉验证

#### 使用方法

```python
from data_service.factors import FactorOptimizer

optimizer = FactorOptimizer()

# 优化因子权重
result = optimizer.optimize_factor_weights(
    factor_data, price_data,
    objective_function='sharpe_ratio',
    method='scipy'
)

# 网格搜索优化
result = optimizer.grid_search_optimization(
    factor_data, price_data, factor_names
)

# 生成优化报告
report = optimizer.generate_optimization_report(result)
```

## 示例工作流

```python
import pandas as pd
from data_service.factors import *

# 1. 计算因子
calculator = FactorCalculator()
factor_data = []
for symbol in symbols:
    factors = calculator.calculate_all_factors(symbol, prices, volumes, financial_data)
    factor_data.append(factors)

# 2. 筛选股票
screener = FactorScreener()
momentum_screener = screener.create_momentum_screener()
screening_results = momentum_screener.screen_stocks(factor_data)

# 3. 回测因子
backtest = FactorBacktest()
backtest_result = backtest.run_factor_backtest(factor_data, price_data)

# 4. 选择股票
selector = StockSelector()
selection_result = selector.select_stocks(
    factor_data, price_data, selection_method='top_n', n=20
)

# 5. 优化权重
optimizer = FactorOptimizer()
optimization_result = optimizer.optimize_factor_weights(
    factor_data, price_data, objective_function='sharpe_ratio'
)

# 6. 生成报告
print(backtest.generate_performance_report(backtest_result))
print(optimizer.generate_optimization_report(optimization_result))
```

## 数据要求

### 输入数据格式

**价格数据：**
```python
price_data = pd.DataFrame({
    'symbol': ['AAPL', 'GOOGL', ...],
    'date': ['2023-01-01', '2023-01-01', ...],
    'close': [150.0, 2800.0, ...],
    'volume': [1000000, 500000, ...]
})
```

**因子数据：**
```python
factor_data = pd.DataFrame({
    'symbol': ['AAPL', 'GOOGL', ...],
    'date': ['2023-01-01', '2023-01-01', ...],
    'factor_name': ['momentum_20d', 'pe_ratio', ...],
    'factor_value': [0.05, 25.0, ...]
})
```

**财务数据：**
```python
financial_data = {
    'price': 150.0,
    'eps': 6.0,
    'book_value_per_share': 25.0,
    'revenue_per_share': 50.0,
    'dividend_per_share': 0.88,
    'net_income': 1000000000,
    'shareholders_equity': 5000000000,
    'total_assets': 10000000000,
    'total_debt': 2000000000,
    'current_assets': 3000000000,
    'current_liabilities': 1500000000
}
```

## 性能考虑

- **数据大小**：模块可以处理大型数据集，但在非常大的股票池中性能可能会下降
- **内存使用**：对于大型数据集，因子计算可能消耗大量内存
- **优化**：尽可能使用向量化操作以获得更好的性能

## 依赖项

- pandas
- numpy
- scipy
- matplotlib
- seaborn

## 贡献

1. Fork 仓库
2. 创建功能分支
3. 进行您的更改
4. 添加测试
5. 提交拉取请求

## 许可证

本项目使用 MIT 许可证。

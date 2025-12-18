# 快速入门：QuantMuse中国市场适配

**功能分支**: `001-china-market-adaptation`
**目标**: 在15分钟内完成中国市场适配功能的基本配置和验证

## 前提条件

### 1. 环境准备

- 操作系统：macOS (Apple Silicon) 或 Linux x86_64
- Python 3.11+
- 已安装QuantMuse基础环境
- 有效的TUSHARE_TOKEN（从config.json读取）
- DEEPSEEK_API_KEY（从config.json读取）
- MINIMAX_API_KEY（从config.json读取）

### 2. 配置文件

确保 `config.json` 文件包含以下配置：

```json
{
  "api_keys": {
    "tushare": {
      "token": "your_tushare_token_here",
      "timeout": 30
    },
    "minimax": {
      "api_key": "your_minimax_api_key_here",
      "base_url": "https://api.minimaxi.com/v1",
      "endpoint": "/chat/completions"
    },
    "deepseek": {
      "api_key": "your_deepseek_api_key_here",
      "base_url": "https://api.deepseek.com/v1",
      "endpoint": "/chat/completions"
    }
  }
}
```

**注意**:

- Minimax base_url根据用户类型选择：国内用户使用 `https://api.minimaxi.com/v1`，国际用户使用 `https://api.minimax.io/v1`
- DeepSeek统一使用 `https://api.deepseek.com/v1`
- 所有AI模型使用OpenAI兼容的 `/chat/completions` endpoint

## 快速开始

### 步骤1：激活中国市场适配功能

```python
# 导入中国市场适配模块
from data_service.config.config_loader import get_config

# 获取配置实例
config = get_config()

# 验证配置
if config.validate():
    print("✅ 环境配置检查通过")
else:
    print("❌ 环境配置检查失败，请检查config.json文件")
```

### 步骤2：配置Tushare数据源

```python
# 配置Tushare数据源
from data_service.fetchers.tushare_fetcher import TushareFetcher

# 创建Tushare数据获取器
fetcher = TushareFetcher()

# 测试数据获取
try:
    # 获取平安银行(000001.SZ)最近5天数据
    data = fetcher.get_daily_data(
        symbol="000001.SZ",
        start_date="2025-12-10",
        end_date="2025-12-17"
    )
    print(f"✅ 成功获取 {len(data)} 条数据")
    print(f"数据来源: {fetcher.get_data_source_info()}")
except Exception as e:
    print(f"❌ 数据获取失败: {e}")
```

### 步骤3：验证T+1交易规则

```python
# 导入A股交易规则
from data_service.rules.ashare_trading import AShareTradingRule

# 创建交易规则实例
rule = AShareTradingRule(market_type="MAIN_BOARD")

# 验证交易规则
print(f"市场类型: {rule.market_type}")
print(f"T+1启用: {rule.t_plus_one_enabled}")
print(f"涨停限制: {rule.price_limit_up * 100}%")
print(f"跌停限制: {rule.price_limit_down * 100}%")
print(f"交易时段: {rule.trading_hours}")

# 测试T+1计算
from datetime import date
buy_date = date(2025, 12, 17)
can_sell_date = rule.calculate_t_plus_one_date(buy_date)
print(f"买入日期: {buy_date}, 可卖出日期: {can_sell_date}")
```

### 步骤4：测试国内AI模型

```python
# 测试DEEPSEEK模型
from data_service.ai.deepseek_model import DeepSeekModel

deepseek = DeepSeekModel()
response = deepseek.chat("请分析当前A股市场趋势")
print(f"✅ DEEPSEEK响应: {response[:100]}...")

# 测试MINIMAX模型
from data_service.ai.minimax_model import MinimaxModel

minimax = MinimaxModel()
response = minimax.chat("生成一个简单的A股投资建议")
print(f"✅ MINIMAX响应: {response[:100]}...")
```

### 步骤5：验证中文界面

```python
# 导入本地化工具
from data_service.localization.chinese import ChineseLocalizer

localizer = ChineseLocalizer()

# 测试数字格式化
amount = 1234567.89
formatted = localizer.format_currency(amount)
print(f"金额格式化: {formatted}")  # 应显示: ¥123.46万

# 测试日期格式化
from datetime import datetime
date_obj = datetime.now()
formatted_date = localizer.format_date(date_obj)
print(f"日期格式化: {formatted_date}")  # 应显示: 2025-12-17

# 测试错误信息
error_msg = localizer.get_error_message("NETWORK_ERROR")
print(f"错误信息: {error_msg}")  # 应显示中文错误信息
```

## 完整验证脚本

创建 `validate_china_market.py` 文件：

```python
#!/usr/bin/env python3
"""
中国市场适配功能验证脚本
"""

import sys
from datetime import date, datetime

def validate_all():
    """验证所有中国市场适配功能"""
    print("=" * 60)
    print("QuantMuse中国市场适配功能验证")
    print("=" * 60)

    results = []

    # 1. 验证环境配置
    try:
        from data_service.adapters.china_market import ChinaMarketAdapter
        adapter = ChinaMarketAdapter()
        if adapter.check_environment():
            results.append(("环境配置", "✅ 通过"))
        else:
            results.append(("环境配置", "❌ 失败"))
    except Exception as e:
        results.append(("环境配置", f"❌ 异常: {e}"))

    # 2. 验证Tushare数据源
    try:
        from data_service.fetchers.tushare_fetcher import TushareFetcher
        fetcher = TushareFetcher()
        data = fetcher.get_daily_data("000001.SZ", "2025-12-16", "2025-12-17")
        if len(data) > 0:
            results.append(("Tushare数据源", f"✅ 通过 ({len(data)}条数据)"))
        else:
            results.append(("Tushare数据源", "⚠️ 无数据返回"))
    except Exception as e:
        results.append(("Tushare数据源", f"❌ 异常: {e}"))

    # 3. 验证T+1规则
    try:
        from data_service.rules.ashare_trading import AShareTradingRule
        rule = AShareTradingRule("MAIN_BOARD")
        can_sell = rule.calculate_t_plus_one_date(date.today())
        results.append(("T+1交易规则", f"✅ 通过 (可卖出: {can_sell})"))
    except Exception as e:
        results.append(("T+1交易规则", f"❌ 异常: {e}"))

    # 4. 验证涨跌幅限制
    try:
        from data_service.processors.price_validator import ChinaMarketPriceValidator
        validator = ChinaMarketPriceValidator()
        is_valid = validator.validate_price("000001.SZ", 15.50, 17.05)
        results.append(("涨跌幅限制", f"✅ 通过 (验证结果: {is_valid})"))
    except Exception as e:
        results.append(("涨跌幅限制", f"❌ 异常: {e}"))

    # 5. 验证AI模型
    try:
        from data_service.ai.deepseek_model import DeepSeekModel
        deepseek = DeepSeekModel()
        response = deepseek.chat("测试")
        if response:
            results.append(("DEEPSEEK模型", "✅ 通过"))
        else:
            results.append(("DEEPSEEK模型", "⚠️ 无响应"))
    except Exception as e:
        results.append(("DEEPSEEK模型", f"❌ 异常: {e}"))

    # 6. 验证本地化
    try:
        from data_service.localization.chinese import ChineseLocalizer
        localizer = ChineseLocalizer()
        formatted = localizer.format_currency(1234567.89)
        results.append(("中文本地化", f"✅ 通过 (示例: {formatted})"))
    except Exception as e:
        results.append(("中文本地化", f"❌ 异常: {e}"))

    # 打印结果
    print("\n验证结果:")
    print("-" * 60)
    for name, result in results:
        print(f"{name:20} {result}")
    print("-" * 60)

    # 统计
    passed = sum(1 for _, r in results if r.startswith("✅"))
    total = len(results)
    print(f"总计: {passed}/{total} 项通过")

    return passed == total

if __name__ == "__main__":
    success = validate_all()
    sys.exit(0 if success else 1)
```

## 常见问题

### Q1: Tushare Token无效怎么办？

**A**:

1. 访问 https://tushare.pro 注册获取Token
2. 更新 `config.json` 文件中的 `api_keys.tushare.token`
3. 重新运行验证脚本

### Q2: DEEPSEEK/MINIMAX API密钥无效怎么办？

**A**:

1. DEEPSEEK: 访问 https://platform.deepseek.com 获取API密钥
2. MINIMAX: 访问 https://api.minimax.chat 获取API密钥
3. 更新 `config.json` 文件对应配置（api_keys.deepseek.api_key 和 api_keys.minimax.api_key）

### Q3: 数据获取速度慢怎么办？

**A**:

1. 检查网络连接
2. 调整 `TUSHARE_TIMEOUT` 参数
3. 考虑使用Tushare专业版提高调用频率

### Q4: 如何查看详细日志？

**A**:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 下一步

验证通过后，可以：

1. **配置中国市场专属策略**

   ```python
   from data_service.strategies.dragon_tiger import DragonTigerStrategy
   strategy = DragonTigerStrategy()
   ```

2. **部署到Linux服务器**
   - 参考 `deployment/linux.md` Linux部署指南
   - 参考 `deployment/docker.md` Docker部署指南

3. **集成到现有系统**
   - 增加数据获取器
   - 更新交易规则配置
   - 切换AI模型提供商

## 支持与反馈

遇到问题请：

1. 检查 `config.json` 文件配置
2. 查看 `logs/china_market.log` 日志文件
3. 提交Issue到项目仓库
4. 联系开发团队: zhangchunzhong@outlook.com

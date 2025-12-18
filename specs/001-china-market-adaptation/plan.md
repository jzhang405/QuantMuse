# Implementation Plan: QuantMuse中国市场适配

**Branch**: `001-china-market-adaptation` | **Date**: 2025-12-17 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-china-market-adaptation/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

将QuantMuse量化交易系统适配中国金融市场，包括：1) 增加Tushare国内合规数据源（A股、港股、基金、期货数据），2) 实现T+1交易制度、涨跌幅限制等中国市场规则，3) 默认禁用境外交易所接口保持合规，4) 全面中英文双语界面和文档，5) 集成国内AI模型（DEEPSEEK/MINIMAX），6) 支持Linux服务器部署。

## Technical Context

**Language/Version**: Python 3.11+（基于现有代码库分析）
**Primary Dependencies**:

- 数据获取：tushare（增加国内合规数据源）
- Web框架：FastAPI, uvicorn（现有）
- AI集成：requests（OpenAI兼容接口，集成国内AI模型DEEPSEEK/MINIMAX）
- 数据处理：pandas, numpy（现有）
- 可视化：matplotlib, plotly（现有）
- 实时数据：websockets, aiohttp（现有）

**Storage**:

- 文件存储：CSV/Parquet格式市场数据
- 缓存：Redis（现有）
- 向量数据库：ChromaDB（现有）
- 配置：JSON/YAML配置文件

**Testing**: pytest, pytest-cov, pytest-asyncio（现有）
**Development Environment**: macOS (Apple Silicon)
**Target Platform**: Linux服务器
**Project Type**: Web应用 + 数据处理服务（混合架构）
**Performance Goals**:

- 数据获取：Tushare API调用延迟<3秒
- 策略回测：单策略1000交易日回测<30秒
- Web响应：页面加载<2秒，API响应<200ms
- AI分析：DEEPSEEK/MINIMAX调用<5秒

**Constraints**:

- 合规性：增加国内合规数据源，保持现有境外数据源功能
- 数据真实性：必须使用真实Tushare数据，禁止mock数据
- 时区：必须使用北京时间(UTC+8)
- 交易规则：必须实现T+1、涨跌幅限制
- 本地化：必须提供完整中英文双语界面和文档

**Scale/Scope**:

- 数据源：支持A股、港股、基金、期货4类市场
- 策略：新增2个中国市场专属策略（龙虎榜、融资融券）
- 用户：支持100+并发用户
- 代码变更：预计修改30+文件，新增20+文件

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**合规性检查 (Compliance Check)**:

- [x] 所有功能必须符合中国金融监管法规要求
  - 增加国内合规数据源（Tushare）
  - 支持A股交易规则（T+1、涨跌幅限制）
  - 数据可存储在境内服务器
- [x] 数据来源必须合规，禁止使用未经授权的境外数据
  - 增加Tushare作为合规数据源选项
  - 增加DEEPSEEK/MINIMAX作为国内AI模型选项
  - 保持现有境外数据源供国际用户使用
- [x] 用户数据和交易数据必须存储在境内服务器
  - 支持Linux服务器部署
  - 提供数据存储位置配置

**数据真实性检查 (Data Authenticity Check)**:

- [x] 明确数据来源和可信度
  - Tushare数据标注明确来源
  - 显示数据更新时间
  - 标注数据可信度等级
- [x] 不得使用模拟数据（mock data）代替真实市场数据
  - Tushare数据均为真实市场数据
  - 数据缺失时明确提示
  - 提供数据质量说明
- [x] 明确标注数据缺失或不可用的限制
  - 数据不可用时显示原因
  - 提供数据覆盖范围说明
  - 标注API调用限制

**本地化检查 (Localization Check)**:

- [x] 适配A股、港股、国债等中国金融市场特性
  - 支持A股、港股、基金、期货
  - 实现T+1交易制度
  - 实现涨跌幅限制（10%/20%）
- [x] 支持中国市场的交易规则（T+1、涨跌停等）
  - T+1持仓管理
  - 涨跌停价格限制
  - 停牌规则处理
- [x] 用户界面和文档使用中英文双语
  - 界面支持中英文切换（默认中文）
  - 错误信息提供中英文版本
  - 文档提供中英文版本

**透明诚信检查 (Transparency Check)**:

- [x] 明确区分已完成功能和计划开发功能
  - 功能状态标注（开发中/已上线）
  - 版本更新说明
  - 功能成熟度评级
- [x] 准确标注功能技术成熟度和可用性
  - 数据源稳定性说明
  - AI模型准确率说明
  - 策略回测结果透明
- [x] 诚实披露系统局限性和风险
  - 数据延迟说明
  - 策略风险提示
  - 系统性能限制说明

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

基于现有项目结构分析，采用混合架构：

```text
# 主要代码结构
data_service/                    # 核心数据服务
├── adapters/                   # 新增：中国市场适配器
│   └── china_market.py         # 中国市场适配主类
├── fetchers/                   # 数据获取器
│   ├── tushare_fetcher.py      # 新增：Tushare数据获取器
│   ├── binance_fetcher.py      # 现有：币安数据获取器
│   └── alpha_vantage_fetcher.py # 现有：Alpha Vantage获取器
├── rules/                      # 新增：交易规则
│   └── ashare_trading.py       # A股交易规则
├── processors/                 # 数据处理器
│   └── price_validator.py      # 修改：增加中国市场价格验证
├── strategies/                 # 交易策略
│   ├── dragon_tiger.py         # 新增：龙虎榜策略
│   └── margin_trading.py       # 新增：融资融券策略
├── ai/                         # AI集成
│   ├── deepseek_model.py       # 新增：DEEPSEEK模型
│   ├── minimax_model.py        # 新增：MINIMAX模型
│   └── openai_model.py         # 现有：OpenAI模型（保留）
├── localization/               # 新增：本地化
│   └── chinese.py              # 中文本地化工具
└── backtest/                   # 回测引擎
    └── position_manager.py     # 修改：增加T+1持仓管理

# Web界面
data_service/web/
├── api_server.py               # 现有API服务器（需扩展）
└── templates_zh/               # 新增：中文模板
    ├── index.html
    └── dashboard.html

# 配置文件
config.example.json             # 现有配置（需扩展中国市场配置）
config.json                     # 配置文件（包含Tushare Token、DEEPSEEK_API_KEY、MINIMAX_API_KEY等）

# 测试文件
tests/
├── test_tushare_fetcher.py     # 新增：Tushare测试
├── test_china_market_rules.py  # 新增：中国市场规则测试
└── test_chinese_localization.py # 新增：本地化测试
```

**Structure Decision**: 基于现有项目结构进行扩展，保持向后兼容性。新增中国市场相关模块，修改现有模块支持中国市场特性，保留原有境外数据源和功能。

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |

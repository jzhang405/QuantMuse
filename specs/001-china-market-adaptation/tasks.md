# Implementation Tasks: QuantMuse中国市场适配

**Feature**: 001-china-market-adaptation
**Branch**: `001-china-market-adaptation`
**Date**: 2025-12-17
**Based on**: [spec.md](./spec.md) and [plan.md](./plan.md)

## Summary

将QuantMuse量化交易系统适配中国金融市场，增加国内数据源和功能，保持现有境外数据源功能。包含5个用户故事，按优先级顺序实施。

## Dependencies & Completion Order

```mermaid
graph TD
    Setup[Phase 1: Setup] --> Foundational[Phase 2: Foundational]
    Foundational --> US1[Phase 3: US1 - Tushare数据源]
    Foundational --> US2[Phase 4: US2 - T+1交易规则]
    US1 --> US3[Phase 5: US3 - 合规性配置]
    US1 --> US4[Phase 6: US4 - 中文本地化]
    US2 --> US5[Phase 7: US5 - 国内AI集成]
    US3 --> Polish[Phase 8: Polish]
    US4 --> Polish
    US5 --> Polish
```

**并行执行机会**:
- US1和US2可并行开始（不同文件）
- US3、US4、US5可并行（不同关注点）
- 每个用户故事内部任务可并行（标记[P]）

## Phase 1: Setup

### 项目初始化配置

- [ ] T001 更新setup.py依赖配置，添加tushare、deepseek-sdk、minimax-sdk到install_requires
- [ ] T002 创建中国市场适配目录结构：data_service/adapters/china_market.py
- [ ] T003 创建Tushare数据获取器目录：data_service/fetchers/tushare_fetcher.py
- [ ] T004 创建A股交易规则目录：data_service/rules/ashare_trading.py
- [ ] T005 创建中国市场策略目录：data_service/strategies/dragon_tiger.py和margin_trading.py
- [ ] T006 创建国内AI模型目录：data_service/ai/deepseek_model.py和minimax_model.py
- [ ] T007 创建中文本地化目录：data_service/localization/chinese.py
- [ ] T008 创建中文模板目录：data_service/web/templates_zh/
- [ ] T009 更新.env.example文件，添加TUSHARE_TOKEN、DEEPSEEK_API_KEY、MINIMAX_API_KEY示例
- [ ] T010 创建测试目录：tests/test_china_market/并初始化__init__.py

## Phase 2: Foundational

### 基础架构和配置

- [ ] T011 创建中国市场适配器基类：data_service/adapters/china_market.py中的ChinaMarketAdapter类
- [ ] T012 更新配置文件解析逻辑，支持中国市场配置节：config.example.json中添加china_market配置
- [ ] T013 创建数据源工厂类，支持Tushare数据源注册：data_service/fetchers/__init__.py中注册TushareFetcher
- [ ] T014 创建BaseFetcher抽象类扩展，支持中国市场数据格式：data_service/fetchers/base.py中添加中国数据格式支持
- [ ] T015 创建时区工具模块，支持北京时间(UTC+8)：data_service/utils/timezone.py中添加ChinaTimezone工具
- [ ] T016 创建数据质量评估工具：data_service/utils/data_quality.py中添加数据质量评级逻辑
- [ ] T017 更新日志配置，支持中文日志输出：data_service/utils/logger.py中添加中文日志格式
- [ ] T018 创建环境检查脚本：scripts/check_china_env.py验证Tushare Token等配置

## Phase 3: US1 - 集成Tushare数据源获取A股数据 (Priority: P1)

**独立测试标准**: 配置TUSHARE_TOKEN并成功获取平安银行(000001.SZ)近30天日线数据，返回完整数据集并标注Tushare来源。

### 数据模型实现

- [ ] T019 [P] [US1] 实现ChinaMarketDataSource实体类：data_service/models/china_market.py中的ChinaMarketDataSource类
- [ ] T020 [P] [US1] 实现MarketDataRecord实体类：data_service/models/china_market.py中的MarketDataRecord类
- [ ] T021 [P] [US1] 创建数据库迁移脚本：migrations/add_china_market_tables.py添加中国市场相关表

### 数据获取器实现

- [ ] T022 [P] [US1] 实现TushareFetcher基类：data_service/fetchers/tushare_fetcher.py中的TushareFetcher类继承BaseFetcher
- [ ] T023 [P] [US1] 实现A股数据获取方法：data_service/fetchers/tushare_fetcher.py中的get_ashare_daily_data方法
- [ ] T024 [P] [US1] 实现港股数据获取方法：data_service/fetchers/tushare_fetcher.py中的get_hk_stock_data方法
- [ ] T025 [P] [US1] 实现基金数据获取方法：data_service/fetchers/tushare_fetcher.py中的get_fund_data方法
- [ ] T026 [P] [US1] 实现期货数据获取方法：data_service/fetchers/tushare_fetcher.py中的get_futures_data方法
- [ ] T027 [P] [US1] 实现数据缓存逻辑：data_service/fetchers/tushare_fetcher.py中的_cache_data方法
- [ ] T028 [P] [US1] 实现错误处理和重试机制：data_service/fetchers/tushare_fetcher.py中的_handle_error方法

### 数据服务层

- [ ] T029 [P] [US1] 创建ChinaMarketDataService：data_service/services/china_market_service.py中的数据服务类
- [ ] T030 [P] [US1] 实现数据同步逻辑：data_service/services/china_market_service.py中的sync_market_data方法
- [ ] T031 [P] [US1] 实现数据质量检查：data_service/services/china_market_service.py中的check_data_quality方法
- [ ] T032 [P] [US1] 实现数据源切换逻辑：data_service/services/china_market_service.py中的switch_data_source方法

### API扩展

- [ ] T033 [P] [US1] 扩展市场数据API端点：data_service/web/api_server.py中添加/get/china-market-data端点
- [ ] T034 [P] [US1] 扩展数据源配置API：data_service/web/api_server.py中添加/post/configure-tushare端点
- [ ] T035 [P] [US1] 扩展数据质量查询API：data_service/web/api_server.py中添加/get/data-quality端点

### 测试

- [ ] T036 [P] [US1] 编写TushareFetcher单元测试：tests/test_china_market/test_tushare_fetcher.py
- [ ] T037 [P] [US1] 编写ChinaMarketDataService集成测试：tests/test_china_market/test_china_market_service.py
- [ ] T038 [P] [US1] 编写API端点测试：tests/test_china_market/test_china_market_api.py

## Phase 4: US2 - 实现T+1交易制度下的策略调仓 (Priority: P1)

**独立测试标准**: 创建移动平均策略，系统在回测中正确应用T+1限制，当日买入股票次日才能卖出。

### 交易规则模型

- [ ] T039 [P] [US2] 实现AShareTradingRule实体类：data_service/models/trading_rules.py中的AShareTradingRule类
- [ ] T040 [P] [US2] 实现PositionRecord实体类（扩展）：data_service/models/positions.py中扩展PositionRecord类添加T+1字段
- [ ] T041 [P] [US2] 创建交易规则配置表迁移：migrations/add_trading_rules_tables.py

### 交易规则引擎

- [ ] T042 [P] [US2] 实现TPlusOneRuleEngine：data_service/rules/tplusone_engine.py中的T+1规则引擎
- [ ] T043 [P] [US2] 实现涨跌幅限制验证器：data_service/rules/price_limit_validator.py中的PriceLimitValidator类
- [ ] T044 [P] [US2] 实现交易时段检查器：data_service/rules/trading_hours_checker.py中的TradingHoursChecker类
- [ ] T045 [P] [US2] 实现停牌规则处理器：data_service/rules/suspension_handler.py中的SuspensionHandler类

### 策略实现

- [ ] T046 [P] [US2] 实现DragonTigerStrategy龙虎榜策略：data_service/strategies/dragon_tiger.py中的DragonTigerStrategy类
- [ ] T047 [P] [US2] 实现MarginTradingStrategy融资融券策略：data_service/strategies/margin_trading.py中的MarginTradingStrategy类
- [ ] T048 [P] [US2] 实现策略参数验证：data_service/strategies/base.py中扩展参数验证支持中国市场规则
- [ ] T049 [P] [US2] 实现策略信号生成器：data_service/strategies/signal_generator.py中添加中国市场信号逻辑

### 持仓管理扩展

- [ ] T050 [P] [US2] 扩展PositionManager支持T+1：data_service/backtest/position_manager.py中添加_calculate_tplus_one_date方法
- [ ] T051 [P] [US2] 实现持仓状态跟踪：data_service/backtest/position_manager.py中添加_track_position_status方法
- [ ] T052 [P] [US2] 实现自动止损止盈：data_service/backtest/position_manager.py中添加_auto_stop_loss_take_profit方法

### API扩展

- [ ] T053 [P] [US2] 扩展策略创建API支持中国市场参数：data_service/web/api_server.py中更新/strategies/create端点
- [ ] T054 [P] [US2] 添加交易规则查询API：data_service/web/api_server.py中添加/get/trading-rules端点
- [ ] T055 [P] [US2] 添加持仓状态查询API：data_service/web/api_server.py中添加/get/position-status端点

### 测试

- [ ] T056 [P] [US2] 编写T+1规则引擎测试：tests/test_china_market/test_tplusone_engine.py
- [ ] T057 [P] [US2] 编写龙虎榜策略测试：tests/test_china_market/test_dragon_tiger_strategy.py
- [ ] T058 [P] [US2] 编写融资融券策略测试：tests/test_china_market/test_margin_trading_strategy.py

## Phase 5: US3 - 移除境外交易所接口保持合规 (Priority: P2)

**独立测试标准**: 检查系统配置文件，确认没有Binance等境外交易所配置项，仅显示国内券商接口。

### 配置管理

- [ ] T059 [P] [US3] 创建合规性配置检查器：data_service/compliance/config_checker.py中的ConfigChecker类
- [ ] T060 [P] [US3] 实现境外接口检测逻辑：data_service/compliance/config_checker.py中的_detect_foreign_interfaces方法
- [ ] T061 [P] [US3] 创建合规性报告生成器：data_service/compliance/report_generator.py中的ReportGenerator类
- [ ] T062 [P] [US3] 更新配置文件模板移除境外交易所示例：config.example.json中移除binance等配置节

### 功能开关

- [ ] T063 [P] [US3] 实现数据源功能开关：data_service/config/feature_flags.py中添加china_market_enabled开关
- [ ] T064 [P] [US3] 实现境外接口禁用中间件：data_service/web/middleware/compliance_middleware.py中的ComplianceMiddleware
- [ ] T065 [P] [US3] 创建合规性监控任务：data_service/tasks/compliance_monitor.py中的定期检查任务

### 用户界面

- [ ] T066 [P] [US3] 更新交易所选择界面仅显示国内选项：data_service/web/templates/exchange_selection.html
- [ ] T067 [P] [US3] 添加合规性状态显示面板：data_service/web/templates/compliance_status.html
- [ ] T068 [P] [US3] 更新配置界面验证逻辑：data_service/web/static/js/config_validation.js中添加境外接口检查

### API扩展

- [ ] T069 [P] [US3] 添加合规性检查API：data_service/web/api_server.py中添加/get/compliance-status端点
- [ ] T070 [P] [US3] 添加配置验证API：data_service/web/api_server.py中添加/post/validate-config端点

### 测试

- [ ] T071 [P] [US3] 编写合规性检查测试：tests/test_china_market/test_compliance_checker.py
- [ ] T072 [P] [US3] 编写配置验证测试：tests/test_china_market/test_config_validation.py

## Phase 6: US4 - 中文界面和人民币格式本地化 (Priority: P2)

**独立测试标准**: 验证系统界面显示中文，数字格式使用万元为单位，货币显示¥，日期格式yyyy-MM-dd，错误信息为中文。

### 本地化配置

- [ ] T073 [P] [US4] 实现ChineseLocalizationConfig实体类：data_service/models/localization.py中的ChineseLocalizationConfig类
- [ ] T074 [P] [US4] 创建本地化配置迁移：migrations/add_localization_tables.py

### 本地化工具

- [ ] T075 [P] [US4] 实现ChineseLocalizer本地化器：data_service/localization/chinese.py中的ChineseLocalizer类
- [ ] T076 [P] [US4] 实现人民币格式化：data_service/localization/chinese.py中的format_currency方法
- [ ] T077 [P] [US4] 实现日期时间格式化：data_service/localization/chinese.py中的format_datetime方法
- [ ] T078 [P] [US4] 实现数字单位转换：data_service/localization/chinese.py中的convert_number_unit方法
- [ ] T079 [P] [US4] 实现错误消息本地化：data_service/localization/chinese.py中的get_error_message方法

### 界面模板

- [ ] T080 [P] [US4] 创建中文基础模板：data_service/web/templates_zh/base.html
- [ ] T081 [P] [US4] 翻译主界面模板：data_service/web/templates_zh/index.html
- [ ] T082 [P] [US4] 翻译仪表板模板：data_service/web/templates_zh/dashboard.html
- [ ] T083 [P] [US4] 翻译策略配置模板：data_service/web/templates_zh/strategy_config.html
- [ ] T084 [P] [US4] 翻译持仓显示模板：data_service/web/templates_zh/positions.html

### 静态资源

- [ ] T085 [P] [US4] 更新CSS支持中文字体：data_service/web/static/css/chinese-fonts.css
- [ ] T086 [P] [US4] 翻译JavaScript提示消息：data_service/web/static/js/messages_zh.js
- [ ] T087 [P] [US4] 创建中文图标资源：data_service/web/static/images/icons_zh/

### API扩展

- [ ] T088 [P] [US4] 添加本地化配置API：data_service/web/api_server.py中添加/get/localization-config端点
- [ ] T089 [P] [US4] 添加语言切换API：data_service/web/api_server.py中添加/post/switch-language端点

### 测试

- [ ] T090 [P] [US4] 编写本地化工具测试：tests/test_china_market/test_chinese_localizer.py
- [ ] T091 [P] [US4] 编写界面渲染测试：tests/test_china_market/test_chinese_templates.py

## Phase 7: US5 - 部署国内云服务商并集成DEEPSEEK/MINIMAX (Priority: P3)

**独立测试标准**: 系统在阿里云/腾讯云环境正常运行，DEEPSEEK和MINIMAX Token能成功调用对应模型。

### AI模型配置

- [ ] T092 [P] [US5] 实现LocalAIModelConfig实体类：data_service/models/ai_models.py中的LocalAIModelConfig类
- [ ] T093 [P] [US5] 创建AI模型配置迁移：migrations/add_ai_model_tables.py

### AI模型集成

- [ ] T094 [P] [US5] 实现DeepSeekModel类：data_service/ai/deepseek_model.py中的DeepSeekModel类继承BaseAIModel
- [ ] T095 [P] [US5] 实现MinimaxModel类：data_service/ai/minimax_model.py中的MinimaxModel类继承BaseAIModel
- [ ] T096 [P] [US5] 实现模型工厂支持国内模型：data_service/ai/model_factory.py中注册国内模型
- [ ] T097 [P] [US5] 实现模型切换逻辑：data_service/ai/model_selector.py中的ModelSelector类

### 部署配置

- [ ] T098 [P] [US5] 创建阿里云部署配置：deployment/aliyun/config.yaml
- [ ] T099 [P] [US5] 创建腾讯云部署配置：deployment/tencent_cloud/config.yaml
- [ ] T100 [P] [US5] 创建Dockerfile国内镜像优化：Dockerfile.china使用国内镜像源
- [ ] T101 [P] [US5] 创建部署脚本：scripts/deploy_china.sh支持国内云部署

### 文档

- [ ] T102 [P] [US5] 编写阿里云部署指南：docs/deployment/aliyun.md
- [ ] T103 [P] [US5] 编写腾讯云部署指南：docs/deployment/tencent_cloud.md
- [ ] T104 [P] [US5] 编写国内AI模型集成指南：docs/integration/china_ai_models.md

### API扩展

- [ ] T105 [P] [US5] 添加AI模型状态API：data_service/web/api_server.py中添加/get/ai-model-status端点
- [ ] T106 [P] [US5] 添加模型切换API：data_service/web/api_server.py中添加/post/switch-ai-model端点

### 测试

- [ ] T107 [P] [US5] 编写DeepSeek模型测试：tests/test_china_market/test_deepseek_model.py
- [ ] T108 [P] [US5] 编写Minimax模型测试：tests/test_china_market/test_minimax_model.py
- [ ] T109 [P] [US5] 编写部署配置测试：tests/test_china_market/test_deployment_config.py

## Phase 8: Polish & Cross-Cutting Concerns

### 性能优化

- [ ] T110 实现Tushare数据缓存优化：data_service/cache/tushare_cache.py中的TushareCache类
- [ ] T111 优化中国市场数据查询性能：data_service/services/china_market_service.py中的_query_optimization方法
- [ ] T112 实现AI模型响应缓存：data_service/cache/ai_response_cache.py中的AIResponseCache类

### 监控和日志

- [ ] T113 添加中国市场数据监控：data_service/monitoring/china_market_monitor.py中的ChinaMarketMonitor类
- [ ] T114 实现合规性审计日志：data_service/logging/compliance_audit_log.py中的ComplianceAuditLogger
- [ ] T115 添加本地化使用统计：data_service/analytics/localization_analytics.py中的LocalizationAnalytics

### 文档完善

- [ ] T116 编写中国市场适配用户手册：docs/user_guide/china_market_adaptation.md
- [ ] T117 编写API扩展文档：docs/api/china_market_api.md
- [ ] T118 编写故障排除指南：docs/troubleshooting/china_market_issues.md
- [ ] T119 更新README添加中国市场功能说明：README_zh.md

### 集成测试

- [ ] T120 编写端到端集成测试：tests/integration/test_china_market_e2e.py
- [ ] T121 编写性能测试：tests/performance/test_china_market_performance.py
- [ ] T122 编写兼容性测试：tests/compatibility/test_backward_compatibility.py

### 最终验证

- [ ] T123 运行完整验证脚本：python scripts/validate_china_market.py
- [ ] T124 执行合规性检查：python scripts/check_compliance.py
- [ ] T125 生成实施报告：python scripts/generate_implementation_report.py

## Parallel Execution Examples

### US1内部并行示例
```bash
# 并行执行数据模型和API任务
python -c "from data_service.models.china_market import ChinaMarketDataSource" &  # T019
python -c "from data_service.fetchers.tushare_fetcher import TushareFetcher" &    # T022
python -c "from data_service.web.api_server import app" &                         # T033
```

### US2内部并行示例
```bash
# 并行执行交易规则和策略任务
python -c "from data_service.rules.tplusone_engine import TPlusOneRuleEngine" &   # T042
python -c "from data_service.strategies.dragon_tiger import DragonTigerStrategy" & # T046
python -c "from data_service.backtest.position_manager import PositionManager" &   # T050
```

### 跨用户故事并行示例
```bash
# US1, US4, US5可并行（不同关注点）
# US1: 数据源集成
python scripts/setup_tushare.py &
# US4: 本地化
python scripts/setup_localization.py &
# US5: AI集成
python scripts/setup_china_ai.py &
```

## Implementation Strategy

### MVP范围（最小可行产品）
1. **核心**: US1 (Tushare数据源集成) + US2基础 (T+1规则)
2. **优先级**: 先实现数据获取和基本交易规则
3. **测试**: 确保Tushare数据获取和T+1计算正确

### 增量交付计划
1. **第1周**: 完成Phase 1-2 (Setup + Foundational) + US1核心
2. **第2周**: 完成US2 (T+1规则) + US4基础 (中文界面)
3. **第3周**: 完成US3 (合规性) + US5 (AI集成)
4. **第4周**: 完成Polish阶段 + 完整测试

### 风险缓解
1. **Tushare API限制**: 实现缓存和限流机制
2. **国内AI模型稳定性**: 双模型冗余，失败降级
3. **向后兼容性**: 保持现有API不变，新增端点
4. **性能影响**: 渐进式启用，性能监控

## Task Statistics

- **总任务数**: 125个任务
- **按阶段分布**:
  - Phase 1 (Setup): 10任务
  - Phase 2 (Foundational): 8任务
  - Phase 3 (US1): 20任务
  - Phase 4 (US2): 20任务
  - Phase 5 (US3): 14任务
  - Phase 6 (US4): 19任务
  - Phase 7 (US5): 18任务
  - Phase 8 (Polish): 16任务

- **并行任务**: 89个任务标记[P]（71%可并行）
- **关键路径**: Setup → Foundational → US1 → 其他用户故事

## Validation Checklist

所有任务格式验证通过：
- ✅ 每个任务都有唯一Task ID (T001-T125)
- ✅ 用户故事阶段任务都有[USx]标签
- ✅ 并行任务标记[P]
- ✅ 每个任务包含具体文件路径
- ✅ 任务描述清晰可执行
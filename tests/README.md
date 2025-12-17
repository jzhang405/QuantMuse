# Tests Directory

## 📋 测试文件列表

本目录包含所有项目的测试文件。

### 核心测试文件

- **test_tushare_fetcher.py** - Tushare 数据获取器测试
  - 全面测试 A 股数据获取功能
  - 包括基础数据、实时数据、基本面数据、市场数据、资金流向、衍生数据等
  - 运行命令: `python test_tushare_fetcher.py`

### 其他测试文件

- **test_binance_fetcher.py** - Binance 数据获取器测试
- **test_data_processor.py** - 数据处理器测试
- **test_integration.py** - 集成测试
- **test_llm_integration.py** - LLM 集成测试
- **conftest.py** - pytest 配置文件

## 🚀 运行测试

### 运行所有测试
```bash
# 在项目根目录运行
pytest tests/ -v
```

### 运行特定测试文件
```bash
# 运行 Tushare 测试
python tests/test_tushare_fetcher.py

# 运行其他测试
pytest tests/test_binance_fetcher.py -v
```

### 使用 pytest 运行
```bash
# 运行所有测试
pytest tests/

# 运行单个测试文件
pytest tests/test_tushare_fetcher.py

# 运行特定测试函数
pytest tests/test_tushare_fetcher.py::TushareFetcherTester::test_connection -v
```

## 📊 测试覆盖率

### Tushare Fetcher 测试结果
- 总测试数: 21
- 通过: 13 ✅
- 失败: 8 ❌
- 通过率: 61.9%

**核心功能测试状态**:
- ✅ 基础数据 (100%)
- ✅ 实时数据 (100%)
- ✅ 市场数据 (100%)
- ⚠️ 基本面数据 (50%)
- ⚠️ 资金流向 (33%)
- ⚠️ 衍生数据 (0%)

## ⚠️ 注意事项

1. **Tushare Token**: 部分测试需要有效的 Tushare Token 才能获取完整数据
2. **交易时间**: 实时数据只能在交易时间获取
3. **网络连接**: 确保网络连接稳定
4. **权限**: 部分高级数据需要更高权限

## 📝 测试报告

详细的测试报告请参考项目根目录下的:
- `TUSHARE_TEST_REPORT.md` - Tushare 测试报告
- `TUSHARE_ENHANCEMENT.md` - Tushare 增强说明

## 🔧 开发指南

### 添加新测试
1. 在适当的测试文件中添加测试函数
2. 使用 `TushareFetcherTester` 类作为模板
3. 遵循命名约定: `test_功能名称`
4. 添加适当的错误处理

### 测试最佳实践
- 每个测试函数应该测试一个特定功能
- 使用 `assert` 语句进行断言
- 提供清晰的测试输出信息
- 处理异常情况
- 记录测试结果

---

**更新日期**: 2025-12-17
**维护者**: Claude Code

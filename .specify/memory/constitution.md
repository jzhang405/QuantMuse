<!--
Sync Impact Report
==================

Version Change: None (initial) → 1.0.0

Modified Principles:
- N/A (Initial version)

Added Sections:
- I. 合规与数据安全优先 (Compliance and Data Security First)
- II. 数据真实性 (Data Authenticity)
- III. 本地化适配 (Localization)
- IV. 透明诚信 (Transparency and Integrity)
- V. 社区协作 (Community Collaboration)
- Additional Constraints (技术架构要求, 数据治理标准)
- Development Workflow (开发流程规范, 质量保证体系)
- Governance (章程修订程序, 版本管理策略, 合规审查要求)

Templates Updated:
✅ .specify/templates/plan-template.md - Added Constitution Check with compliance, data authenticity, localization, and transparency checks
✅ .specify/templates/spec-template.md - Added Compliance Requirements (CMP-xxx) and Data Authenticity Requirements (DAT-xxx)
✅ .specify/templates/tasks-template.md - Added compliance review and data authenticity verification tasks
✅ .specify/templates/checklist-template.md - Added Compliance and Data Authenticity checklist categories

Follow-up TODOs:
- None. All placeholder tokens have been resolved.
-->

# QuantMuse Constitution
<!-- 项目章程 - QuantMuse量化交易系统核心原则与治理规范 -->

## Core Principles

### I. 合规与数据安全优先

所有功能开发必须严格遵循中国金融监管法规，包括但不限于《证券法》《期货交易管理条例》《数据安全法》等相关法律法规。

**MUST**:
- 确保所有功能符合国内交易规则和监管要求
- 所有用户数据和交易数据必须存储在境内合规服务器
- 采用国内合规数据源，禁止使用未经授权的境外数据
- 建立完善的数据访问控制和审计机制
- 定期进行合规性审查和安全评估

**RATIONALE**: 金融交易系统涉及用户资金安全和金融市场稳定，合规性和数据安全是系统运行的底线要求。违反监管法规将面临法律风险，威胁用户资产安全。

### II. 数据真实性

系统**必须**使用经核实的真实市场数据，严禁编造、篡改或使用模拟数据（mock data）。对于无法实现的功能或无法获取的数据，必须明确说明限制，不得通过虚假数据或功能误导用户。

**MUST**:
- 所有市场数据必须来源于合规数据提供商
- 数据处理过程必须保留原始数据完整性
- 明确标注数据来源、更新时间和可信度
- 对于数据缺失或不可用的场景，必须透明说明
- 禁止任何形式的数据造假或美化

**RATIONALE**: 量化交易依赖准确的市场数据做出投资决策，虚假数据将直接导致错误的交易信号，威胁用户资金安全。数据真实性是系统可信度的核心基础。

### III. 本地化适配

针对中国金融市场特性进行深度优化，包括A股、港股、国债等市场特点，优化数据接口、策略模型和风险控制逻辑。

**MUST**:
- 支持A股、港股、国债、期货等中国主要金融市场
- 适配中国市场的交易规则（如T+1、涨跌停限制等）
- 优化针对中国市场的量化策略模型
- 集成中国特色的风险控制指标和方法
- 提供中文用户界面和文档

**RATIONALE**: 中国金融市场具有独特的制度设计和交易规则，只有深度本地化才能为国内用户提供真正有价值的量化交易服务。通用的国际规则无法满足中国投资者的实际需求。

### IV. 透明诚信

功能开发以实际可行性为前提，"能干就干，不会干就明确说明限制"，杜绝通过技术手段伪造功能效果或数据结果。

**MUST**:
- 明确区分已完成功能和计划开发功能
- 准确标注功能的技术成熟度和可用性
- 诚实披露系统的技术局限性和风险
- 不得夸大功能效果或误导用户期望
- 提供清晰的功能使用指南和限制说明

**RATIONALE**: 用户基于对系统的信任做出投资决策，虚假的或不成熟的功能可能导致用户做出错误的投资选择。透明诚信是建立用户信任的基础。

### V. 社区协作

保留原项目开源协作模式，鼓励国内开发者贡献本地化功能（如沪深市场策略、中文文档等），但所有贡献必须严格遵守数据真实性原则。

**MUST**:
- 维护开放透明的开源协作环境
- 建立清晰的新功能贡献流程和审查标准
- 鼓励贡献符合中国市场的本地化功能
- 所有贡献必须经过合规性和数据真实性审查
- 提供中文开发者文档和社区支持

**RATIONALE**: 开源社区的集体智慧能够加速系统完善，特别是针对中国市场的本地化改进。但必须确保社区贡献不会破坏系统的合规性和数据真实性底线。

## Additional Constraints

### 技术架构要求

**MUST**:
- 优先使用经过验证的成熟技术栈
- 确保系统具备高可用性和容错能力
- 建立完善的日志记录和监控体系
- 支持水平扩展以应对用户增长

**RATIONALE**: 量化交易系统需要处理大量实时数据，对系统稳定性和性能要求极高。技术架构必须能够支撑业务需求同时确保系统可靠性。

### 数据治理标准

**MUST**:
- 建立数据质量管理标准
- 实施数据血缘追踪机制
- 定期进行数据质量评估
- 制定数据异常处理流程

**RATIONALE**: 高质量的数据是量化分析的基础，建立完善的数据治理体系能够确保分析结果的准确性和可信度。

## Development Workflow

### 开发流程规范

**MUST**:
- 所有新功能必须通过代码审查
- 关键功能必须进行充分测试
- 重大变更需要社区讨论和共识
- 保持详细的开发文档和变更记录

**RATIONALE**: 规范的开发流程能够保证代码质量和系统稳定性，避免因个人操作失误影响整体系统。

### 质量保证体系

**MUST**:
- 建立自动化测试覆盖关键功能
- 实施持续集成/持续部署(CI/CD)
- 定期进行安全漏洞扫描
- 建立用户反馈响应机制

**RATIONALE**: 质量保证是系统长期稳定运行的基础，通过自动化工具和流程能够及时发现和解决问题。

## Governance

### 章程修订程序

章程修订必须经过以下流程：
1. 提出修订提案并说明修订理由
2. 在社区进行充分讨论（不少于2周）
3. 获得核心维护者的一致同意
4. 更新版本号和生效日期
5. 通知所有用户和开发者

### 版本管理策略

- **MAJOR.MINOR.PATCH** 格式
- MAJOR：不兼容的章程修订
- MINOR：新增原则或重要扩展
- PATCH：文字优化、澄清说明

### 合规审查要求

所有代码变更必须通过合规性检查：
- 新增功能必须符合监管要求
- 数据处理必须符合数据安全法
- 文档和界面必须使用中文
- 第三方依赖必须经过安全评估

**Version**: 1.0.0 | **Ratified**: 2025-12-13 | **Last Amended**: 2025-12-13
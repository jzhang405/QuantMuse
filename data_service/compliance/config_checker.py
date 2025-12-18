"""
合规性配置检查器

用于检查系统配置是否合规，特别是检查是否默认禁用了境外交易所接口。
"""

import os
import re
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ComplianceIssue:
    """合规性问题"""
    severity: str  # 'ERROR', 'WARNING', 'INFO'
    category: str  # 'FOREIGN_EXCHANGE', 'DATA_SOURCE', 'AI_MODEL', 'STORAGE'
    message: str
    file_path: Optional[str] = None
    config_key: Optional[str] = None
    recommendation: Optional[str] = None


@dataclass
class ComplianceReport:
    """合规性报告"""
    timestamp: str
    total_issues: int
    errors: int
    warnings: int
    infos: int
    is_compliant: bool
    issues: List[ComplianceIssue] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'timestamp': self.timestamp,
            'total_issues': self.total_issues,
            'errors': self.errors,
            'warnings': self.warnings,
            'infos': self.infos,
            'is_compliant': self.is_compliant,
            'issues': [
                {
                    'severity': issue.severity,
                    'category': issue.category,
                    'message': issue.message,
                    'file_path': issue.file_path,
                    'config_key': issue.config_key,
                    'recommendation': issue.recommendation
                }
                for issue in self.issues
            ]
        }


class ConfigChecker:
    """合规性配置检查器"""

    # 境外交易所列表
    FOREIGN_EXCHANGES = [
        'binance', 'okx', 'bybit', 'kucoin', 'huobi',
        'coinbase', 'kraken', 'gemini', 'bitfinex',
        'karken', 'gate.io', 'mexc', 'bitget'
    ]

    # 境外数据源列表
    FOREIGN_DATA_SOURCES = [
        'alpha_vantage', 'yahoo_finance', 'polygon',
        'iex_cloud', 'finnhub', ' Quandl'
    ]

    # 境外AI模型列表
    FOREIGN_AI_MODELS = [
        'openai', 'anthropic', 'cohere', 'ai21',
        'huggingface', 'stability_ai'
    ]

    def __init__(self, config_path: str = "config.json"):
        """
        初始化合规性检查器

        Args:
            config_path: 配置文件路径
        """
        self.config_path = Path(config_path)
        self.config_data: Optional[Dict[str, Any]] = None

    def load_config(self) -> bool:
        """
        加载配置文件

        Returns:
            bool: 是否成功加载
        """
        try:
            if not self.config_path.exists():
                logger.warning(f"配置文件不存在: {self.config_path}")
                return False

            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config_data = json.load(f)

            logger.info(f"配置文件加载成功: {self.config_path}")
            return True

        except json.JSONDecodeError as e:
            logger.error(f"配置文件JSON格式错误: {e}")
            return False
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            return False

    def check_foreign_exchanges(self) -> List[ComplianceIssue]:
        """
        检查境外交易所配置

        Returns:
            List[ComplianceIssue]: 发现的问题列表
        """
        issues = []

        if not self.config_data:
            return issues

        # 检查配置中的交易所相关设置
        config_str = json.dumps(self.config_data, ensure_ascii=False).lower()

        for exchange in self.FOREIGN_EXCHANGES:
            if exchange in config_str:
                # 检查是否明确标记为禁用
                is_disabled = self._is_exchange_disabled(exchange)

                if is_disabled:
                    issues.append(ComplianceIssue(
                        severity='INFO',
                        category='FOREIGN_EXCHANGE',
                        message=f"境外交易所 {exchange} 已明确禁用",
                        config_key='exchanges',
                        recommendation=f"继续保持 {exchange} 为禁用状态"
                    ))
                else:
                    issues.append(ComplianceIssue(
                        severity='WARNING',
                        category='FOREIGN_EXCHANGE',
                        message=f"发现境外交易所配置 {exchange}，建议默认禁用",
                        config_key='exchanges',
                        recommendation=f"在配置中明确设置 {exchange}.enabled = false"
                    ))

        return issues

    def _is_exchange_disabled(self, exchange: str) -> bool:
        """
        检查交易所是否被禁用

        Args:
            exchange: 交易所名称

        Returns:
            bool: 是否禁用
        """
        if not self.config_data:
            return False

        # 检查各种可能的配置路径
        possible_keys = [
            f"exchanges.{exchange}.enabled",
            f"data_sources.{exchange}.enabled",
            f"exchanges.{exchange}",
            f"foreign_exchanges.{exchange}.enabled"
        ]

        for key in possible_keys:
            if self._get_config_value(key) is not None:
                value = self._get_config_value(key)
                if isinstance(value, bool) and not value:
                    return True
                elif isinstance(value, str) and value.lower() in ['false', 'disabled', 'inactive']:
                    return True

        return False

    def _get_config_value(self, key: str) -> Any:
        """
        获取配置值

        Args:
            key: 配置键，支持点号分隔的嵌套键

        Returns:
            Any: 配置值
        """
        if not self.config_data:
            return None

        keys = key.split('.')
        value = self.config_data

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return None

        return value

    def detect_foreign_interfaces(self) -> List[ComplianceIssue]:
        """
        检测境外接口配置

        Returns:
            List[ComplianceIssue]: 发现的问题列表
        """
        issues = []

        if not self.config_data:
            return issues

        # 检测境外交易所接口
        exchange_issues = self.check_foreign_exchanges()
        issues.extend(exchange_issues)

        # 检测境外数据源
        data_source_issues = self._check_foreign_data_sources()
        issues.extend(data_source_issues)

        # 检测境外AI模型
        ai_model_issues = self._check_foreign_ai_models()
        issues.extend(ai_model_issues)

        # 检测数据存储位置
        storage_issues = self._check_data_storage_location()
        issues.extend(storage_issues)

        return issues

    def _check_foreign_data_sources(self) -> List[ComplianceIssue]:
        """检查境外数据源"""
        issues = []

        if not self.config_data:
            return issues

        config_str = json.dumps(self.config_data, ensure_ascii=False).lower()

        for source in self.FOREIGN_DATA_SOURCES:
            if source in config_str:
                # 检查是否禁用
                is_disabled = self._is_data_source_disabled(source)

                if not is_disabled:
                    issues.append(ComplianceIssue(
                        severity='WARNING',
                        category='DATA_SOURCE',
                        message=f"发现境外数据源配置 {source}",
                        config_key='data_sources',
                        recommendation=f"考虑使用国内合规数据源（如Tushare）"
                    ))

        return issues

    def _is_data_source_disabled(self, source: str) -> bool:
        """检查数据源是否禁用"""
        if not self.config_data:
            return False

        possible_keys = [
            f"data_sources.{source}.enabled",
            f"api_keys.{source}.enabled"
        ]

        for key in possible_keys:
            value = self._get_config_value(key)
            if isinstance(value, bool) and not value:
                return True

        return False

    def _check_foreign_ai_models(self) -> List[ComplianceIssue]:
        """检查境外AI模型"""
        issues = []

        if not self.config_data:
            return issues

        config_str = json.dumps(self.config_data, ensure_ascii=False).lower()

        for model in self.FOREIGN_AI_MODELS:
            if model in config_str:
                issues.append(ComplianceIssue(
                    severity='INFO',
                    category='AI_MODEL',
                    message=f"检测到境外AI模型 {model}",
                    config_key='ai',
                    recommendation=f"优先使用国内AI模型（DeepSeek、MiniMax）"
                ))

        return issues

    def _check_data_storage_location(self) -> List[ComplianceIssue]:
        """检查数据存储位置"""
        issues = []

        if not self.config_data:
            return issues

        # 检查合规性配置
        compliance_config = self.config_data.get('compliance', {})
        storage_location = compliance_config.get('data_storage_location', 'CN')

        if storage_location != 'CN':
            issues.append(ComplianceIssue(
                severity='ERROR',
                category='STORAGE',
                message=f"数据存储位置设置为 {storage_location}，建议设置为 CN（中国境内）",
                config_key='compliance.data_storage_location',
                recommendation="将数据存储位置设置为 CN 以符合监管要求"
            ))

        return issues

    def generate_report(self) -> ComplianceReport:
        """
        生成合规性报告

        Returns:
            ComplianceReport: 合规性报告
        """
        from datetime import datetime

        # 加载配置
        if not self.load_config():
            # 如果无法加载配置，返回错误报告
            return ComplianceReport(
                timestamp=datetime.now().isoformat(),
                total_issues=1,
                errors=1,
                warnings=0,
                infos=0,
                is_compliant=False,
                issues=[ComplianceIssue(
                    severity='ERROR',
                    category='CONFIG',
                    message='无法加载配置文件',
                    recommendation='请确保 config.json 文件存在且格式正确'
                )]
            )

        # 执行检查
        issues = self.detect_foreign_interfaces()

        # 统计问题数量
        errors = sum(1 for issue in issues if issue.severity == 'ERROR')
        warnings = sum(1 for issue in issues if issue.severity == 'WARNING')
        infos = sum(1 for issue in issues if issue.severity == 'INFO')

        # 判断是否合规（允许有INFO级别问题，但不允许ERROR）
        is_compliant = errors == 0

        return ComplianceReport(
            timestamp=datetime.now().isoformat(),
            total_issues=len(issues),
            errors=errors,
            warnings=warnings,
            infos=infos,
            is_compliant=is_compliant,
            issues=issues
        )

    def print_report(self, report: ComplianceReport):
        """
        打印报告

        Args:
            report: 合规性报告
        """
        print("\n" + "=" * 80)
        print("合规性检查报告")
        print("=" * 80)

        print(f"\n检查时间: {report.timestamp}")
        print(f"合规状态: {'✅ 合规' if report.is_compliant else '❌ 不合规'}")
        print(f"总问题数: {report.total_issues}")
        print(f"  - 错误: {report.errors}")
        print(f"  - 警告: {report.warnings}")
        print(f"  - 信息: {report.infos}")

        if report.issues:
            print("\n问题详情:")
            print("-" * 80)

            for i, issue in enumerate(report.issues, 1):
                print(f"\n{i}. [{issue.severity}] {issue.category}")
                print(f"   消息: {issue.message}")
                if issue.config_key:
                    print(f"   配置键: {issue.config_key}")
                if issue.recommendation:
                    print(f"   建议: {issue.recommendation}")
        else:
            print("\n✅ 未发现合规性问题")

        print("\n" + "=" * 80)


def main():
    """主函数 - 用于命令行测试"""
    checker = ConfigChecker()
    report = checker.generate_report()
    checker.print_report(report)

    # 保存报告到文件
    report_path = Path("compliance_report.json")
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report.to_dict(), f, ensure_ascii=False, indent=2)

    print(f"\n报告已保存到: {report_path}")


if __name__ == "__main__":
    main()

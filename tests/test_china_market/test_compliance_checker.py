"""
合规性检查器测试

测试合规性配置检查器的功能。
"""

import pytest
import json
from pathlib import Path
from datetime import datetime

from data_service.compliance.config_checker import ConfigChecker, ComplianceIssue, ComplianceReport


class TestConfigChecker:
    """配置检查器测试"""

    def setup_method(self):
        """测试前准备"""
        self.temp_config_path = Path("test_config.json")
        self.checker = ConfigChecker(str(self.temp_config_path))

    def teardown_method(self):
        """测试后清理"""
        try:
            if self.temp_config_path.exists():
                self.temp_config_path.unlink()
        except FileNotFoundError:
            pass

    def test_load_config_success(self):
        """测试成功加载配置"""
        # 创建测试配置
        test_config = {
            "api_keys": {
                "tushare": {
                    "token": "test_token",
                    "timeout": 30
                }
            },
            "compliance": {
                "data_storage_location": "CN"
            }
        }

        with open(self.temp_config_path, 'w') as f:
            json.dump(test_config, f)

        # 加载配置
        result = self.checker.load_config()

        assert result is True
        assert self.checker.config_data is not None

    def test_load_config_not_exists(self):
        """测试配置文件不存在"""
        if self.temp_config_path.exists():
            self.temp_config_path.unlink()

        result = self.checker.load_config()

        assert result is False

    def test_check_foreign_exchanges(self):
        """测试境外交易所检查"""
        test_config = {
            "api_keys": {
                "binance": {
                    "api_key": "test_key",
                    "enabled": False
                }
            }
        }

        with open(self.temp_config_path, 'w') as f:
            json.dump(test_config, f)

        self.checker.load_config()
        issues = self.checker.check_foreign_exchanges()

        assert len(issues) > 0
        assert any(issue.category == 'FOREIGN_EXCHANGE' for issue in issues)

    def test_check_data_storage_location(self):
        """测试数据存储位置检查"""
        test_config = {
            "compliance": {
                "data_storage_location": "US"
            }
        }

        with open(self.temp_config_path, 'w') as f:
            json.dump(test_config, f)

        self.checker.load_config()
        issues = self.checker._check_data_storage_location()

        assert len(issues) > 0
        assert any(issue.category == 'STORAGE' for issue in issues)

    def test_generate_report(self):
        """测试生成报告"""
        test_config = {
            "api_keys": {
                "tushare": {
                    "token": "test_token"
                }
            },
            "compliance": {
                "data_storage_location": "CN"
            }
        }

        with open(self.temp_config_path, 'w') as f:
            json.dump(test_config, f)

        report = self.checker.generate_report()

        assert isinstance(report, ComplianceReport)
        assert report.timestamp is not None
        assert report.total_issues >= 0
        assert isinstance(report.is_compliant, bool)

    def test_detect_foreign_interfaces(self):
        """测试检测境外接口"""
        test_config = {
            "api_keys": {
                "binance": {
                    "api_key": "test_key",
                    "enabled": True
                },
                "openai": {
                    "api_key": "test_key"
                }
            }
        }

        with open(self.temp_config_path, 'w') as f:
            json.dump(test_config, f)

        self.checker.load_config()
        issues = self.checker.detect_foreign_interfaces()

        assert len(issues) > 0


class TestComplianceIssue:
    """合规性问题测试"""

    def test_create_issue(self):
        """测试创建问题"""
        issue = ComplianceIssue(
            severity='ERROR',
            category='FOREIGN_EXCHANGE',
            message='测试消息',
            config_key='test.key',
            recommendation='测试建议'
        )

        assert issue.severity == 'ERROR'
        assert issue.category == 'FOREIGN_EXCHANGE'
        assert issue.message == '测试消息'
        assert issue.config_key == 'test.key'
        assert issue.recommendation == '测试建议'


class TestComplianceReport:
    """合规性报告测试"""

    def test_to_dict(self):
        """测试转换为字典"""
        issue = ComplianceIssue(
            severity='WARNING',
            category='DATA_SOURCE',
            message='测试问题'
        )

        report = ComplianceReport(
            timestamp=datetime.now().isoformat(),
            total_issues=1,
            errors=0,
            warnings=1,
            infos=0,
            is_compliant=True,
            issues=[issue]
        )

        report_dict = report.to_dict()

        assert 'timestamp' in report_dict
        assert 'total_issues' in report_dict
        assert 'issues' in report_dict
        assert len(report_dict['issues']) == 1
        assert report_dict['issues'][0]['severity'] == 'WARNING'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

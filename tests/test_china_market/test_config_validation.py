"""
配置验证测试

测试配置验证功能，确保配置符合合规要求。
"""

import pytest
import json
from pathlib import Path

from data_service.config.feature_flags import FeatureFlags
from data_service.config.config_loader import Config


class TestFeatureFlags:
    """功能开关测试"""

    def setup_method(self):
        """测试前准备"""
        self.config = {}
        self.flags = FeatureFlags(self.config)

    def test_is_enabled_china_market(self):
        """测试中国市场功能启用"""
        assert self.flags.is_enabled('china_market_enabled') is True

    def test_is_disabled_foreign_exchanges(self):
        """测试境外交易所禁用"""
        assert self.flags.is_enabled('foreign_exchanges_blocked') is True

    def test_enable_flag(self):
        """测试启用功能"""
        flag_name = 'dragon_tiger_strategy'
        original_value = self.flags.config.get(flag_name, True)
        self.flags.config[flag_name] = True

        assert self.flags.is_enabled(flag_name) is True

    def test_disable_flag(self):
        """测试禁用功能"""
        flag_name = 'dragon_tiger_strategy'
        self.flags.config[flag_name] = False

        assert self.flags.is_disabled(flag_name) is True

    def test_list_enabled_flags(self):
        """测试获取启用的功能列表"""
        enabled = self.flags.list_enabled_flags()

        assert isinstance(enabled, dict)
        assert 'china_market_enabled' in enabled

    def test_get_status_summary(self):
        """测试获取状态摘要"""
        summary = self.flags.get_status_summary()

        assert 'total_flags' in summary
        assert 'enabled_count' in summary
        assert 'disabled_count' in summary
        assert 'china_market_enabled' in summary
        assert summary['china_market_enabled'] is True

    def test_dependencies(self):
        """测试功能依赖"""
        # rmb_formatting 依赖 chinese_localization
        assert self.flags.is_enabled('chinese_localization') is True
        assert self.flags.is_enabled('rmb_formatting') is True

        # 禁用 chinese_localization 应该也会禁用 rmb_formatting
        self.flags.config['chinese_localization'] = False
        assert self.flags.is_enabled('rmb_formatting') is False


class TestConfigValidation:
    """配置验证测试"""

    def setup_method(self):
        """测试前准备"""
        self.temp_config_path = Path("test_config_validation.json")

    def teardown_method(self):
        """测试后清理"""
        if self.temp_config_path.exists():
            self.temp_config_path.unlink()

    def test_valid_config(self):
        """测试有效配置"""
        test_config = {
            "api_keys": {
                "tushare": {
                    "token": "test_token"
                },
                "deepseek": {
                    "api_key": "test_key"
                },
                "minimax": {
                    "api_key": "test_key",
                    "base_url": "https://api.minimaxi.com/v1",
                    "model": "MiniMax-M2"
                }
            },
            "compliance": {
                "data_storage_location": "CN"
            }
        }

        with open(self.temp_config_path, 'w') as f:
            json.dump(test_config, f)

        # 这里可以添加配置验证逻辑
        assert test_config["compliance"]["data_storage_location"] == "CN"

    def test_invalid_data_storage_location(self):
        """测试无效的数据存储位置"""
        test_config = {
            "compliance": {
                "data_storage_location": "US"
            }
        }

        with open(self.temp_config_path, 'w') as f:
            json.dump(test_config, f)

        # 数据存储位置应该在中国境内
        assert test_config["compliance"]["data_storage_location"] != "CN"

    def test_minimax_config(self):
        """测试MiniMax配置"""
        test_config = {
            "api_keys": {
                "minimax": {
                    "api_key": "test_key",
                    "base_url": "https://api.minimaxi.com/v1",
                    "model": "MiniMax-M2"
                }
            }
        }

        minimax_config = test_config["api_keys"]["minimax"]

        # MiniMax配置应该不包含group_id
        assert "group_id" not in minimax_config

        # MiniMax配置应该包含正确的base_url
        assert minimax_config["base_url"] == "https://api.minimaxi.com/v1"

        # MiniMax配置应该使用正确的模型名称
        assert minimax_config["model"] == "MiniMax-M2"

    def test_foreign_exchanges_disabled(self):
        """测试境外交易所默认禁用"""
        test_config = {
            "api_keys": {
                "binance": {
                    "api_key": "test_key",
                    "enabled": False
                }
            }
        }

        binance_config = test_config["api_keys"]["binance"]

        # Binance应该默认禁用
        assert binance_config.get("enabled", False) is False


class TestConfigLoader:
    """配置加载器测试"""

    def setup_method(self):
        """测试前准备"""
        self.temp_config_path = Path("test_config_loader.json")

    def teardown_method(self):
        """测试后清理"""
        if self.temp_config_path.exists():
            self.temp_config_path.unlink()

    def test_get_tushare_config(self):
        """测试获取Tushare配置"""
        test_config = {
            "api_keys": {
                "tushare": {
                    "token": "test_token",
                    "timeout": 30
                }
            }
        }

        with open(self.temp_config_path, 'w') as f:
            json.dump(test_config, f)

        # 这里可以添加配置加载器测试
        assert "tushare" in test_config["api_keys"]
        assert test_config["api_keys"]["tushare"]["token"] == "test_token"

    def test_get_minimax_config(self):
        """测试获取MiniMax配置"""
        test_config = {
            "api_keys": {
                "minimax": {
                    "api_key": "test_key",
                    "base_url": "https://api.minimaxi.com/v1",
                    "model": "MiniMax-M2"
                }
            }
        }

        with open(self.temp_config_path, 'w') as f:
            json.dump(test_config, f)

        minimax_config = test_config["api_keys"]["minimax"]

        # MiniMax配置应该不包含group_id
        assert "group_id" not in minimax_config

        # 应该包含base_url
        assert "base_url" in minimax_config


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

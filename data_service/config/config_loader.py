"""
配置加载器模块

提供统一的配置管理，从 config.json 文件加载所有配置，包括敏感信息。
支持环境变量覆盖配置项，但主要配置源为 config.json 文件。
"""

import json
import os
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Union
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class ConfigError(Exception):
    """配置相关错误"""
    pass


class AIModelType(str, Enum):
    """AI模型类型枚举"""
    DEEPSEEK = "deepseek"
    MINIMAX = "minimax"
    OPENAI = "openai"


@dataclass
class TushareConfig:
    """Tushare API配置"""
    token: str
    timeout: int = 30

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TushareConfig":
        """从字典创建配置"""
        return cls(
            token=data.get("token", ""),
            timeout=data.get("timeout", 30)
        )


@dataclass
class DeepSeekConfig:
    """DeepSeek API配置"""
    api_key: str
    base_url: str = "https://api.deepseek.com"
    model: str = "deepseek-chat"

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DeepSeekConfig":
        """从字典创建配置"""
        return cls(
            api_key=data.get("api_key", ""),
            base_url=data.get("base_url", "https://api.deepseek.com"),
            model=data.get("model", "deepseek-chat")
        )


@dataclass
class MinimaxConfig:
    """Minimax API配置"""
    api_key: str
    group_id: str
    model: str = "abab5.5-chat"

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MinimaxConfig":
        """从字典创建配置"""
        return cls(
            api_key=data.get("api_key", ""),
            group_id=data.get("group_id", ""),
            model=data.get("model", "abab5.5-chat")
        )


@dataclass
class ChinaMarketConfig:
    """中国市场配置"""
    enabled: bool = True
    t_plus_one_enabled: bool = True
    price_limit_enabled: bool = True
    trading_hours_enabled: bool = True

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChinaMarketConfig":
        """从字典创建配置"""
        trading_rules = data.get("trading_rules", {})
        t_plus_one = trading_rules.get("t_plus_one", {})
        price_limit = trading_rules.get("price_limit", {})
        trading_hours = trading_rules.get("trading_hours", {})

        return cls(
            enabled=data.get("enabled", True),
            t_plus_one_enabled=t_plus_one.get("enabled", True),
            price_limit_enabled=price_limit.get("enabled", True),
            trading_hours_enabled=trading_hours.get("enabled", True)
        )


@dataclass
class LocalizationConfig:
    """本地化配置"""
    language: str = "zh-CN"
    region: str = "CN"
    currency: str = "CNY"
    currency_symbol: str = "¥"
    date_format: str = "yyyy-MM-dd"
    time_format: str = "HH:mm:ss"
    timezone: str = "Asia/Shanghai"
    number_decimal_places: int = 2
    use_thousand_separator: bool = True
    thousand_separator: str = ","
    decimal_separator: str = "."
    auto_convert_units: bool = True
    unit_threshold: int = 10000
    show_currency_symbol: bool = True
    compact_numbers: bool = True

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LocalizationConfig":
        """从字典创建配置"""
        return cls(
            language=data.get("language", "zh-CN"),
            region=data.get("region", "CN"),
            currency=data.get("currency", "CNY"),
            currency_symbol=data.get("currency_symbol", "¥"),
            date_format=data.get("date_format", "yyyy-MM-dd"),
            time_format=data.get("time_format", "HH:mm:ss"),
            timezone=data.get("timezone", "Asia/Shanghai"),
            number_decimal_places=data.get("number_decimal_places", 2),
            use_thousand_separator=data.get("use_thousand_separator", True),
            thousand_separator=data.get("thousand_separator", ","),
            decimal_separator=data.get("decimal_separator", "."),
            auto_convert_units=data.get("auto_convert_units", True),
            unit_threshold=data.get("unit_threshold", 10000),
            show_currency_symbol=data.get("show_currency_symbol", True),
            compact_numbers=data.get("compact_numbers", True)
        )


class Config:
    """主配置类"""

    _instance = None
    _config_data: Dict[str, Any] = field(default_factory=dict)

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self) -> None:
        """加载配置文件"""
        config_paths = [
            Path("config.json"),
            Path("config.example.json"),
            Path.home() / ".quantmuse" / "config.json"
        ]

        config_path = None
        for path in config_paths:
            if path.exists():
                config_path = path
                break

        if not config_path:
            logger.warning("未找到配置文件，将使用默认配置")
            self._config_data = self._get_default_config()
            return

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self._config_data = json.load(f)
            logger.info(f"配置文件加载成功: {config_path}")
        except json.JSONDecodeError as e:
            logger.error(f"配置文件JSON格式错误: {e}")
            raise ConfigError(f"配置文件格式错误: {e}")
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            raise ConfigError(f"加载配置文件失败: {e}")

    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            "api_keys": {
                "tushare": {"token": "", "timeout": 30},
                "deepseek": {"api_key": "", "base_url": "https://api.deepseek.com", "model": "deepseek-chat"},
                "minimax": {"api_key": "", "group_id": "", "model": "abab5.5-chat"}
            },
            "china_market": {
                "enabled": True,
                "trading_rules": {
                    "t_plus_one": {"enabled": True, "settlement_days": 1},
                    "price_limit": {"enabled": True},
                    "trading_hours": {"enabled": True}
                }
            },
            "localization": {
                "language": "zh-CN",
                "region": "CN",
                "currency": "CNY",
                "currency_symbol": "¥",
                "date_format": "yyyy-MM-dd",
                "time_format": "HH:mm:ss",
                "timezone": "Asia/Shanghai"
            }
        }

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        keys = key.split('.')
        value = self._config_data

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        # 允许环境变量覆盖配置值
        env_key = key.upper().replace('.', '_')
        env_value = os.getenv(env_key)
        if env_value is not None:
            # 尝试将环境变量值转换为适当类型
            if isinstance(value, bool):
                env_value = env_value.lower() in ('true', '1', 'yes', 'on')
            elif isinstance(value, int):
                try:
                    env_value = int(env_value)
                except ValueError:
                    pass
            elif isinstance(value, float):
                try:
                    env_value = float(env_value)
                except ValueError:
                    pass
            value = env_value

        return value

    def get_api_keys(self) -> Dict[str, Any]:
        """获取API密钥配置"""
        return self.get("api_keys", {})

    def get_tushare_config(self) -> TushareConfig:
        """获取Tushare配置"""
        api_keys = self.get_api_keys()
        tushare_config = api_keys.get("tushare", {})
        return TushareConfig.from_dict(tushare_config)

    def get_deepseek_config(self) -> DeepSeekConfig:
        """获取DeepSeek配置"""
        api_keys = self.get_api_keys()
        deepseek_config = api_keys.get("deepseek", {})
        return DeepSeekConfig.from_dict(deepseek_config)

    def get_minimax_config(self) -> MinimaxConfig:
        """获取Minimax配置"""
        api_keys = self.get_api_keys()
        minimax_config = api_keys.get("minimax", {})
        return MinimaxConfig.from_dict(minimax_config)

    def get_china_market_config(self) -> ChinaMarketConfig:
        """获取中国市场配置"""
        china_market = self.get("china_market", {})
        return ChinaMarketConfig.from_dict(china_market)

    def get_localization_config(self) -> LocalizationConfig:
        """获取本地化配置"""
        localization = self.get("localization", {})
        return LocalizationConfig.from_dict(localization)

    def validate(self) -> bool:
        """验证配置是否有效"""
        errors = []

        # 验证Tushare配置
        tushare_config = self.get_tushare_config()
        if not tushare_config.token:
            errors.append("Tushare token未配置")

        # 验证AI模型配置（至少一个可用）
        deepseek_config = self.get_deepseek_config()
        minimax_config = self.get_minimax_config()

        if not deepseek_config.api_key and not minimax_config.api_key:
            errors.append("至少需要配置一个AI模型（DeepSeek或Minimax）")

        if minimax_config.api_key and not minimax_config.group_id:
            errors.append("Minimax配置不完整：缺少group_id")

        if errors:
            logger.warning(f"配置验证失败: {', '.join(errors)}")
            return False

        logger.info("配置验证通过")
        return True

    def reload(self) -> None:
        """重新加载配置"""
        self._load_config()


# 全局配置实例
config = Config()


def get_config() -> Config:
    """获取配置实例"""
    return config
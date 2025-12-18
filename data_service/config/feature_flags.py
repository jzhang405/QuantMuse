"""
功能开关配置

管理系统中各种功能的启用/禁用状态，特别关注中国市场相关功能。
"""

import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class FeatureStatus(Enum):
    """功能状态枚举"""
    ENABLED = "enabled"
    DISABLED = "disabled"
    BETA = "beta"
    DEPRECATED = "deprecated"


@dataclass
class FeatureFlag:
    """功能开关"""
    name: str
    status: FeatureStatus
    description: str
    default_value: bool = True
    dependencies: list = field(default_factory=list)
    environment: str = "production"
    rollout_percentage: int = 100


class FeatureFlags:
    """功能开关管理器"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化功能开关

        Args:
            config: 功能开关配置
        """
        self.config = config or {}
        self.flags: Dict[str, FeatureFlag] = {}
        self._initialize_flags()

    def _initialize_flags(self):
        """初始化所有功能开关"""
        # 中国市场相关功能
        self.flags['china_market_enabled'] = FeatureFlag(
            name='china_market_enabled',
            status=FeatureStatus.ENABLED,
            description='启用中国市场适配功能',
            default_value=True
        )

        self.flags['tushare_data_source'] = FeatureFlag(
            name='tushare_data_source',
            status=FeatureStatus.ENABLED,
            description='启用Tushare数据源',
            default_value=True,
            dependencies=['china_market_enabled']
        )

        self.flags['t_plus_one_trading'] = FeatureFlag(
            name='t_plus_one_trading',
            status=FeatureStatus.ENABLED,
            description='启用T+1交易制度',
            default_value=True,
            dependencies=['china_market_enabled']
        )

        self.flags['price_limit_validation'] = FeatureFlag(
            name='price_limit_validation',
            status=FeatureStatus.ENABLED,
            description='启用涨跌幅限制验证',
            default_value=True,
            dependencies=['china_market_enabled']
        )

        self.flags['dragon_tiger_strategy'] = FeatureFlag(
            name='dragon_tiger_strategy',
            status=FeatureStatus.ENABLED,
            description='启用龙虎榜策略',
            default_value=True
        )

        self.flags['margin_trading_strategy'] = FeatureFlag(
            name='margin_trading_strategy',
            status=FeatureStatus.ENABLED,
            description='启用融资融券策略',
            default_value=True
        )

        # 境外接口合规性控制
        self.flags['foreign_exchanges_blocked'] = FeatureFlag(
            name='foreign_exchanges_blocked',
            status=FeatureStatus.ENABLED,
            description='默认禁用境外交易所接口',
            default_value=True
        )

        self.flags['foreign_data_sources_blocked'] = FeatureFlag(
            name='foreign_data_sources_blocked',
            status=FeatureStatus.ENABLED,
            description='默认禁用境外数据源',
            default_value=True
        )

        self.flags['foreign_ai_models_blocked'] = FeatureFlag(
            name='foreign_ai_models_blocked',
            status=FeatureStatus.ENABLED,
            description='默认禁用境外AI模型',
            default_value=True
        )

        # 本地化功能
        self.flags['chinese_localization'] = FeatureFlag(
            name='chinese_localization',
            status=FeatureStatus.ENABLED,
            description='启用中文本地化',
            default_value=True
        )

        self.flags['rmb_formatting'] = FeatureFlag(
            name='rmb_formatting',
            status=FeatureStatus.ENABLED,
            description='启用人民币格式',
            default_value=True,
            dependencies=['chinese_localization']
        )

        self.flags['chinese_timezone'] = FeatureFlag(
            name='chinese_timezone',
            status=FeatureStatus.ENABLED,
            description='启用中国时区',
            default_value=True,
            dependencies=['chinese_localization']
        )

        # 国内AI模型
        self.flags['deepseek_model'] = FeatureFlag(
            name='deepseek_model',
            status=FeatureStatus.ENABLED,
            description='启用DeepSeek AI模型',
            default_value=True
        )

        self.flags['minimax_model'] = FeatureFlag(
            name='minimax_model',
            status=FeatureStatus.ENABLED,
            description='启用MiniMax AI模型',
            default_value=True
        )

        # 部署相关
        self.flags['linux_deployment'] = FeatureFlag(
            name='linux_deployment',
            status=FeatureStatus.ENABLED,
            description='启用Linux服务器部署',
            default_value=True
        )

        self.flags['docker_deployment'] = FeatureFlag(
            name='docker_deployment',
            status=FeatureStatus.ENABLED,
            description='启用Docker部署',
            default_value=True
        )

    def is_enabled(self, flag_name: str) -> bool:
        """
        检查功能是否启用

        Args:
            flag_name: 功能开关名称

        Returns:
            bool: 是否启用
        """
        if flag_name not in self.flags:
            logger.warning(f"未知的功能开关: {flag_name}")
            return False

        flag = self.flags[flag_name]

        # 检查依赖
        for dep in flag.dependencies:
            if not self.is_enabled(dep):
                logger.debug(f"功能 {flag_name} 依赖 {dep}，当前未启用")
                return False

        # 从配置中获取实际值（如果存在）
        config_value = self.config.get(flag_name)
        if config_value is not None:
            return bool(config_value)

        # 返回默认值
        return flag.default_value

    def is_disabled(self, flag_name: str) -> bool:
        """
        检查功能是否禁用

        Args:
            flag_name: 功能开关名称

        Returns:
            bool: 是否禁用
        """
        return not self.is_enabled(flag_name)

    def get_flag(self, flag_name: str) -> Optional[FeatureFlag]:
        """
        获取功能开关对象

        Args:
            flag_name: 功能开关名称

        Returns:
            Optional[FeatureFlag]: 功能开关对象
        """
        return self.flags.get(flag_name)

    def list_enabled_flags(self) -> Dict[str, FeatureFlag]:
        """
        获取所有启用的功能开关

        Returns:
            Dict[str, FeatureFlag]: 启用的功能开关字典
        """
        return {name: flag for name, flag in self.flags.items()
                if self.is_enabled(name)}

    def list_disabled_flags(self) -> Dict[str, FeatureFlag]:
        """
        获取所有禁用的功能开关

        Returns:
            Dict[str, FeatureFlag]: 禁用的功能开关字典
        """
        return {name: flag for name, flag in self.flags.items()
                if not self.is_enabled(name)}

    def enable_flag(self, flag_name: str):
        """
        启用功能开关

        Args:
            flag_name: 功能开关名称
        """
        if flag_name in self.flags:
            logger.info(f"启用功能开关: {flag_name}")
            self.config[flag_name] = True
        else:
            logger.error(f"未知的功能开关: {flag_name}")

    def disable_flag(self, flag_name: str):
        """
        禁用功能开关

        Args:
            flag_name: 功能开关名称
        """
        if flag_name in self.flags:
            logger.info(f"禁用功能开关: {flag_name}")
            self.config[flag_name] = False
        else:
            logger.error(f"未知的功能开关: {flag_name}")

    def get_status_summary(self) -> Dict[str, Any]:
        """
        获取功能状态摘要

        Returns:
            Dict[str, Any]: 状态摘要
        """
        enabled = self.list_enabled_flags()
        disabled = self.list_disabled_flags()

        return {
            'total_flags': len(self.flags),
            'enabled_count': len(enabled),
            'disabled_count': len(disabled),
            'enabled_flags': list(enabled.keys()),
            'disabled_flags': list(disabled.keys()),
            'china_market_enabled': self.is_enabled('china_market_enabled'),
            'foreign_exchanges_blocked': self.is_enabled('foreign_exchanges_blocked')
        }

    def print_status(self):
        """打印功能开关状态"""
        print("\n" + "=" * 80)
        print("功能开关状态")
        print("=" * 80)

        summary = self.get_status_summary()

        print(f"\n总计: {summary['total_flags']} 个功能开关")
        print(f"启用: {summary['enabled_count']} 个")
        print(f"禁用: {summary['disabled_count']} 个")

        print("\n启用的功能:")
        for flag_name in summary['enabled_flags']:
            flag = self.flags[flag_name]
            print(f"  ✅ {flag_name:<40} {flag.description}")

        if summary['disabled_flags']:
            print("\n禁用的功能:")
            for flag_name in summary['disabled_flags']:
                flag = self.flags[flag_name]
                print(f"  ❌ {flag_name:<40} {flag.description}")

        print("\n" + "=" * 80)


# 全局实例
_feature_flags_instance: Optional[FeatureFlags] = None


def get_feature_flags(config: Optional[Dict[str, Any]] = None) -> FeatureFlags:
    """
    获取功能开关实例

    Args:
        config: 配置字典

    Returns:
        FeatureFlags: 功能开关实例
    """
    global _feature_flags_instance

    if _feature_flags_instance is None or config is not None:
        _feature_flags_instance = FeatureFlags(config)

    return _feature_flags_instance


def is_china_market_enabled() -> bool:
    """检查中国市场功能是否启用"""
    return get_feature_flags().is_enabled('china_market_enabled')


def is_foreign_exchange_blocked() -> bool:
    """检查境外交易所是否被阻止"""
    return get_feature_flags().is_enabled('foreign_exchanges_blocked')


def is_tushare_enabled() -> bool:
    """检查Tushare数据源是否启用"""
    return get_feature_flags().is_enabled('tushare_data_source')


def is_deepseek_enabled() -> bool:
    """检查DeepSeek模型是否启用"""
    return get_feature_flags().is_enabled('deepseek_model')


def is_minimax_enabled() -> bool:
    """检查MiniMax模型是否启用"""
    return get_feature_flags().is_enabled('minimax_model')


def is_chinese_localization_enabled() -> bool:
    """检查中文本地化是否启用"""
    return get_feature_flags().is_enabled('chinese_localization')


def main():
    """主函数 - 用于命令行测试"""
    flags = get_feature_flags()
    flags.print_status()

    # 测试功能检查
    print("\n功能检查测试:")
    print(f"  中国市场启用: {is_china_market_enabled()}")
    print(f"  Tushare启用: {is_tushare_enabled()}")
    print(f"  境外交易所阻止: {is_foreign_exchange_blocked()}")
    print(f"  DeepSeek启用: {is_deepseek_enabled()}")
    print(f"  MiniMax启用: {is_minimax_enabled()}")


if __name__ == "__main__":
    main()

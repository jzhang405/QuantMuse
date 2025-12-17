"""
中国市场适配器模块

提供中国市场数据源和交易规则的适配接口。
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class ChinaMarketAdapter(ABC):
    """中国市场适配器基类"""

    def __init__(self, config: Dict[str, Any]):
        """
        初始化中国市场适配器

        Args:
            config: 配置字典，包含中国市场相关配置
        """
        self.config = config
        self._initialized = False

    @abstractmethod
    def initialize(self) -> bool:
        """
        初始化适配器

        Returns:
            bool: 初始化是否成功
        """
        pass

    @abstractmethod
    def get_market_data(self, symbol: str, data_type: str, **kwargs) -> Dict[str, Any]:
        """
        获取市场数据

        Args:
            symbol: 股票代码（如：000001.SZ）
            data_type: 数据类型（daily, minute, tick等）
            **kwargs: 其他参数

        Returns:
            Dict[str, Any]: 市场数据
        """
        pass

    @abstractmethod
    def validate_trading_rule(self, rule_type: str, params: Dict[str, Any]) -> bool:
        """
        验证交易规则

        Args:
            rule_type: 规则类型（tplusone, price_limit等）
            params: 规则参数

        Returns:
            bool: 规则是否有效
        """
        pass

    @abstractmethod
    def format_localization(self, data: Any, format_type: str) -> str:
        """
        格式化本地化数据

        Args:
            data: 原始数据
            format_type: 格式化类型（currency, date, number等）

        Returns:
            str: 格式化后的字符串
        """
        pass

    def is_initialized(self) -> bool:
        """
        检查适配器是否已初始化

        Returns:
            bool: 是否已初始化
        """
        return self._initialized

    def get_config(self) -> Dict[str, Any]:
        """
        获取当前配置

        Returns:
            Dict[str, Any]: 配置字典
        """
        return self.config.copy()

    def update_config(self, new_config: Dict[str, Any]) -> bool:
        """
        更新配置

        Args:
            new_config: 新配置

        Returns:
            bool: 更新是否成功
        """
        try:
            self.config.update(new_config)
            logger.info("中国市场适配器配置已更新")
            return True
        except Exception as e:
            logger.error(f"更新配置失败: {e}")
            return False


class DefaultChinaMarketAdapter(ChinaMarketAdapter):
    """默认中国市场适配器实现"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.data_source = None
        self.trading_rules = {}
        self.localizer = None

    def initialize(self) -> bool:
        """初始化默认适配器"""
        try:
            # 初始化数据源
            data_source_type = self.config.get('data_source', 'tushare')
            if data_source_type == 'tushare':
                # 这里会延迟导入Tushare数据源
                from data_service.fetchers.tushare_fetcher import TushareFetcher
                token = self.config.get('tushare_token')
                if not token:
                    logger.warning("Tushare Token未配置，数据获取功能将受限")
                self.data_source = TushareFetcher(token=token)

            # 初始化交易规则
            self._init_trading_rules()

            # 初始化本地化器
            from data_service.localization.chinese import ChineseLocalizer
            self.localizer = ChineseLocalizer()

            self._initialized = True
            logger.info("默认中国市场适配器初始化成功")
            return True

        except Exception as e:
            logger.error(f"初始化中国市场适配器失败: {e}")
            return False

    def _init_trading_rules(self):
        """初始化交易规则"""
        # T+1交易规则
        self.trading_rules['tplusone'] = {
            'enabled': True,
            'description': 'T+1交易制度，当日买入次日才能卖出',
            'validate_method': self._validate_tplusone
        }

        # 涨跌幅限制规则
        self.trading_rules['price_limit'] = {
            'enabled': True,
            'description': 'A股涨跌幅限制（主板10%，创业板20%）',
            'validate_method': self._validate_price_limit
        }

        # 交易时段规则
        self.trading_rules['trading_hours'] = {
            'enabled': True,
            'description': 'A股交易时段（9:30-11:30, 13:00-15:00）',
            'validate_method': self._validate_trading_hours
        }

    def get_market_data(self, symbol: str, data_type: str, **kwargs) -> Dict[str, Any]:
        """获取市场数据"""
        if not self._initialized or not self.data_source:
            return {'error': '适配器未初始化或数据源不可用'}

        try:
            if data_type == 'daily':
                return self.data_source.get_ashare_daily_data(symbol, **kwargs)
            elif data_type == 'minute':
                return self.data_source.get_minute_data(symbol, **kwargs)
            else:
                return {'error': f'不支持的数据类型: {data_type}'}
        except Exception as e:
            logger.error(f"获取市场数据失败: {e}")
            return {'error': str(e)}

    def validate_trading_rule(self, rule_type: str, params: Dict[str, Any]) -> bool:
        """验证交易规则"""
        if rule_type not in self.trading_rules:
            logger.warning(f"未知的交易规则类型: {rule_type}")
            return False

        rule = self.trading_rules[rule_type]
        if not rule['enabled']:
            return True  # 规则禁用时默认通过

        try:
            return rule['validate_method'](params)
        except Exception as e:
            logger.error(f"验证交易规则失败: {e}")
            return False

    def format_localization(self, data: Any, format_type: str) -> str:
        """格式化本地化数据"""
        if not self.localizer:
            return str(data)

        try:
            if format_type == 'currency':
                return self.localizer.format_currency(data)
            elif format_type == 'date':
                return self.localizer.format_datetime(data)
            elif format_type == 'number':
                return self.localizer.convert_number_unit(data)
            else:
                return str(data)
        except Exception as e:
            logger.error(f"格式化本地化数据失败: {e}")
            return str(data)

    def _validate_tplusone(self, params: Dict[str, Any]) -> bool:
        """验证T+1规则"""
        # 这里实现T+1规则验证逻辑
        # 示例：检查买入日期和卖出日期
        buy_date = params.get('buy_date')
        sell_date = params.get('sell_date')

        if not buy_date or not sell_date:
            return False

        # 简单验证：卖出日期必须晚于买入日期
        # 实际实现中需要更复杂的逻辑
        return sell_date > buy_date

    def _validate_price_limit(self, params: Dict[str, Any]) -> bool:
        """验证涨跌幅限制"""
        price = params.get('price')
        prev_close = params.get('prev_close')
        market_type = params.get('market_type', 'main')  # main: 主板, gem: 创业板

        if price is None or prev_close is None:
            return False

        if market_type == 'main':
            limit_rate = 0.10  # 主板10%
        elif market_type == 'gem':
            limit_rate = 0.20  # 创业板20%
        else:
            return False

        price_change = (price - prev_close) / prev_close
        return abs(price_change) <= limit_rate

    def _validate_trading_hours(self, params: Dict[str, Any]) -> bool:
        """验证交易时段"""
        trade_time = params.get('trade_time')
        # 这里实现交易时段验证逻辑
        # 示例：简单返回True，实际需要检查时间是否在交易时段内
        return True


def create_china_market_adapter(config: Dict[str, Any]) -> ChinaMarketAdapter:
    """
    创建中国市场适配器工厂函数

    Args:
        config: 配置字典

    Returns:
        ChinaMarketAdapter: 适配器实例
    """
    adapter_type = config.get('adapter_type', 'default')

    if adapter_type == 'default':
        return DefaultChinaMarketAdapter(config)
    else:
        logger.warning(f"未知的适配器类型: {adapter_type}，使用默认适配器")
        return DefaultChinaMarketAdapter(config)
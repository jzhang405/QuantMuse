"""
A股交易规则模块

实现中国A股市场的交易规则，包括：
1. T+1交易制度
2. 涨跌幅限制
3. 交易时段
4. 停牌规则
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from datetime import datetime, time, timedelta
import logging
from enum import Enum

logger = logging.getLogger(__name__)


class TradingRuleType(Enum):
    """交易规则类型枚举"""
    T_PLUS_ONE = "t_plus_one"  # T+1交易制度
    PRICE_LIMIT = "price_limit"  # 涨跌幅限制
    TRADING_HOURS = "trading_hours"  # 交易时段
    SUSPENSION = "suspension"  # 停牌规则
    MARGIN_TRADING = "margin_trading"  # 融资融券规则


class MarketType(Enum):
    """市场类型枚举"""
    MAIN_BOARD = "main_board"  # 主板
    GEM = "gem"  # 创业板
    STAR_MARKET = "star_market"  # 科创板
    BEIJING = "beijing"  # 北交所


class TradingRule(ABC):
    """交易规则基类"""

    def __init__(self, rule_type: TradingRuleType, config: Dict[str, Any]):
        """
        初始化交易规则

        Args:
            rule_type: 规则类型
            config: 规则配置
        """
        self.rule_type = rule_type
        self.config = config
        self.enabled = config.get('enabled', True)

    @abstractmethod
    def validate(self, trade_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证交易是否符合规则

        Args:
            trade_data: 交易数据

        Returns:
            Dict[str, Any]: 验证结果，包含是否通过和详细信息
        """
        pass

    @abstractmethod
    def get_description(self) -> str:
        """
        获取规则描述

        Returns:
            str: 规则描述
        """
        pass

    def is_enabled(self) -> bool:
        """
        检查规则是否启用

        Returns:
            bool: 是否启用
        """
        return self.enabled

    def update_config(self, new_config: Dict[str, Any]) -> bool:
        """
        更新规则配置

        Args:
            new_config: 新配置

        Returns:
            bool: 更新是否成功
        """
        try:
            self.config.update(new_config)
            if 'enabled' in new_config:
                self.enabled = new_config['enabled']
            logger.info(f"规则 {self.rule_type.value} 配置已更新")
            return True
        except Exception as e:
            logger.error(f"更新规则配置失败: {e}")
            return False


class TPlusOneRule(TradingRule):
    """T+1交易规则"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(TradingRuleType.T_PLUS_ONE, config)
        self.settlement_days = config.get('settlement_days', 1)  # 结算天数，A股为1

    def validate(self, trade_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证T+1规则

        Args:
            trade_data: 交易数据，应包含：
                - action: 'buy' 或 'sell'
                - symbol: 股票代码
                - trade_date: 交易日期
                - position_data: 持仓数据（对于卖出操作）

        Returns:
            Dict[str, Any]: 验证结果
        """
        if not self.enabled:
            return {'passed': True, 'message': 'T+1规则已禁用'}

        try:
            action = trade_data.get('action')
            symbol = trade_data.get('symbol')
            trade_date = trade_data.get('trade_date')

            if not all([action, symbol, trade_date]):
                return {
                    'passed': False,
                    'message': '缺少必要的交易数据',
                    'details': {'missing_fields': ['action', 'symbol', 'trade_date']}
                }

            if action == 'buy':
                # 买入操作不受T+1限制
                return {
                    'passed': True,
                    'message': '买入操作符合T+1规则',
                    'details': {'action': 'buy', 'rule': 'T+1'}
                }

            elif action == 'sell':
                # 卖出操作需要检查持仓日期
                position_data = trade_data.get('position_data')
                if not position_data:
                    return {
                        'passed': False,
                        'message': '卖出操作缺少持仓数据',
                        'details': {'action': 'sell', 'error': 'missing_position_data'}
                    }

                # 检查持仓买入日期
                buy_date = position_data.get('buy_date')
                if not buy_date:
                    return {
                        'passed': False,
                        'message': '持仓数据缺少买入日期',
                        'details': {'action': 'sell', 'error': 'missing_buy_date'}
                    }

                # 计算持仓天数
                if isinstance(trade_date, str):
                    trade_date = datetime.strptime(trade_date, '%Y-%m-%d')
                if isinstance(buy_date, str):
                    buy_date = datetime.strptime(buy_date, '%Y-%m-%d')

                holding_days = (trade_date - buy_date).days

                # T+1规则：买入后至少1个交易日才能卖出
                if holding_days < self.settlement_days:
                    return {
                        'passed': False,
                        'message': f'违反T+1规则：持仓不足{self.settlement_days}个交易日',
                        'details': {
                            'action': 'sell',
                            'buy_date': buy_date.strftime('%Y-%m-%d'),
                            'sell_date': trade_date.strftime('%Y-%m-%d'),
                            'holding_days': holding_days,
                            'required_days': self.settlement_days
                        }
                    }

                return {
                    'passed': True,
                    'message': '卖出操作符合T+1规则',
                    'details': {
                        'action': 'sell',
                        'buy_date': buy_date.strftime('%Y-%m-%d'),
                        'sell_date': trade_date.strftime('%Y-%m-%d'),
                        'holding_days': holding_days,
                        'rule': 'T+1'
                    }
                }

            else:
                return {
                    'passed': False,
                    'message': f'未知的交易动作: {action}',
                    'details': {'action': action, 'error': 'unknown_action'}
                }

        except Exception as e:
            logger.error(f"验证T+1规则失败: {e}")
            return {
                'passed': False,
                'message': f'T+1规则验证异常: {str(e)}',
                'details': {'error': str(e)}
            }

    def get_description(self) -> str:
        """获取规则描述"""
        return f"T+{self.settlement_days}交易制度：买入后至少{self.settlement_days}个交易日才能卖出"


class PriceLimitRule(TradingRule):
    """涨跌幅限制规则"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(TradingRuleType.PRICE_LIMIT, config)
        # 默认涨跌幅限制
        self.limits = config.get('limits', {
            'main_board': 0.10,  # 主板10%
            'gem': 0.20,  # 创业板20%
            'star_market': 0.20,  # 科创板20%
            'beijing': 0.30  # 北交所30%
        })

    def validate(self, trade_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证涨跌幅限制

        Args:
            trade_data: 交易数据，应包含：
                - price: 交易价格
                - prev_close: 前收盘价
                - market_type: 市场类型
                - symbol: 股票代码

        Returns:
            Dict[str, Any]: 验证结果
        """
        if not self.enabled:
            return {'passed': True, 'message': '涨跌幅限制规则已禁用'}

        try:
            price = trade_data.get('price')
            prev_close = trade_data.get('prev_close')
            market_type = trade_data.get('market_type', 'main_board')
            symbol = trade_data.get('symbol', '')

            if price is None or prev_close is None:
                return {
                    'passed': False,
                    'message': '缺少价格数据',
                    'details': {'missing_fields': ['price', 'prev_close']}
                }

            if prev_close == 0:
                return {
                    'passed': False,
                    'message': '前收盘价不能为0',
                    'details': {'prev_close': prev_close, 'error': 'zero_prev_close'}
                }

            # 获取涨跌幅限制
            limit_rate = self.limits.get(market_type, 0.10)  # 默认10%

            # 计算涨跌幅
            price_change = (price - prev_close) / prev_close

            # 检查是否超过涨跌幅限制
            if abs(price_change) > limit_rate:
                return {
                    'passed': False,
                    'message': f'价格超过涨跌幅限制: {price_change:.2%} > {limit_rate:.0%}',
                    'details': {
                        'price': price,
                        'prev_close': prev_close,
                        'price_change': price_change,
                        'limit_rate': limit_rate,
                        'market_type': market_type,
                        'symbol': symbol
                    }
                }

            return {
                'passed': True,
                'message': f'价格符合涨跌幅限制: {price_change:.2%} ≤ {limit_rate:.0%}',
                'details': {
                    'price': price,
                    'prev_close': prev_close,
                    'price_change': price_change,
                    'limit_rate': limit_rate,
                    'market_type': market_type,
                    'symbol': symbol
                }
            }

        except Exception as e:
            logger.error(f"验证涨跌幅限制失败: {e}")
            return {
                'passed': False,
                'message': f'涨跌幅限制验证异常: {str(e)}',
                'details': {'error': str(e)}
            }

    def get_description(self) -> str:
        """获取规则描述"""
        limits_desc = []
        for market, limit in self.limits.items():
            limits_desc.append(f"{market}: {limit:.0%}")
        return f"涨跌幅限制规则: {', '.join(limits_desc)}"


class TradingHoursRule(TradingRule):
    """交易时段规则"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(TradingRuleType.TRADING_HOURS, config)
        # 默认交易时段（A股）
        self.trading_hours = config.get('trading_hours', {
            'morning_session': {'start': '09:30', 'end': '11:30'},
            'afternoon_session': {'start': '13:00', 'end': '15:00'}
        })

    def validate(self, trade_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证交易时段

        Args:
            trade_data: 交易数据，应包含：
                - trade_time: 交易时间
                - trade_date: 交易日期

        Returns:
            Dict[str, Any]: 验证结果
        """
        if not self.enabled:
            return {'passed': True, 'message': '交易时段规则已禁用'}

        try:
            trade_time = trade_data.get('trade_time')
            trade_date = trade_data.get('trade_date')

            if not trade_time:
                return {
                    'passed': False,
                    'message': '缺少交易时间',
                    'details': {'missing_fields': ['trade_time']}
                }

            # 解析交易时间
            if isinstance(trade_time, str):
                if ' ' in trade_time:
                    # 包含日期的字符串
                    dt = datetime.strptime(trade_time, '%Y-%m-%d %H:%M:%S')
                else:
                    # 仅时间字符串
                    dt = datetime.strptime(trade_time, '%H:%M:%S')
            elif isinstance(trade_time, datetime):
                dt = trade_time
            else:
                return {
                    'passed': False,
                    'message': '交易时间格式错误',
                    'details': {'trade_time': trade_time, 'error': 'invalid_format'}
                }

            # 检查是否为交易日
            if trade_date:
                if isinstance(trade_date, str):
                    trade_date_dt = datetime.strptime(trade_date, '%Y-%m-%d')
                else:
                    trade_date_dt = trade_date

                # 这里可以添加交易日历检查
                # 暂时只检查是否为周末
                if trade_date_dt.weekday() >= 5:  # 5=周六, 6=周日
                    return {
                        'passed': False,
                        'message': '非交易日（周末）',
                        'details': {
                            'trade_date': trade_date_dt.strftime('%Y-%m-%d'),
                            'weekday': trade_date_dt.weekday(),
                            'is_weekend': True
                        }
                    }

            # 检查交易时段
            time_only = dt.time()
            in_trading_hours = False
            session_info = {}

            for session_name, session_time in self.trading_hours.items():
                start_time = datetime.strptime(session_time['start'], '%H:%M').time()
                end_time = datetime.strptime(session_time['end'], '%H:%M').time()

                if start_time <= time_only <= end_time:
                    in_trading_hours = True
                    session_info = {
                        'session': session_name,
                        'start': session_time['start'],
                        'end': session_time['end']
                    }
                    break

            if not in_trading_hours:
                return {
                    'passed': False,
                    'message': '非交易时段',
                    'details': {
                        'trade_time': dt.strftime('%H:%M:%S'),
                        'trading_hours': self.trading_hours,
                        'session_info': session_info
                    }
                }

            return {
                'passed': True,
                'message': '交易时段有效',
                'details': {
                    'trade_time': dt.strftime('%H:%M:%S'),
                    'session': session_info.get('session'),
                    'in_trading_hours': True
                }
            }

        except Exception as e:
            logger.error(f"验证交易时段失败: {e}")
            return {
                'passed': False,
                'message': f'交易时段验证异常: {str(e)}',
                'details': {'error': str(e)}
            }

    def get_description(self) -> str:
        """获取规则描述"""
        sessions = []
        for session_name, session_time in self.trading_hours.items():
            sessions.append(f"{session_name}: {session_time['start']}-{session_time['end']}")
        return f"交易时段规则: {', '.join(sessions)}"


class AShareTradingRulesEngine:
    """A股交易规则引擎"""

    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化A股交易规则引擎

        Args:
            config: 规则配置
        """
        self.config = config or {}
        self.rules: Dict[TradingRuleType, TradingRule] = {}
        self._init_rules()

    def _init_rules(self):
        """初始化所有规则"""
        # T+1规则
        tplusone_config = self.config.get('t_plus_one', {'enabled': True, 'settlement_days': 1})
        self.rules[TradingRuleType.T_PLUS_ONE] = TPlusOneRule(tplusone_config)

        # 涨跌幅限制规则
        price_limit_config = self.config.get('price_limit', {'enabled': True})
        self.rules[TradingRuleType.PRICE_LIMIT] = PriceLimitRule(price_limit_config)

        # 交易时段规则
        trading_hours_config = self.config.get('trading_hours', {'enabled': True})
        self.rules[TradingRuleType.TRADING_HOURS] = TradingHoursRule(trading_hours_config)

        logger.info("A股交易规则引擎初始化完成")

    def validate_trade(self, trade_data: Dict[str, Any],
                       rule_types: Optional[List[TradingRuleType]] = None) -> Dict[str, Any]:
        """
        验证交易

        Args:
            trade_data: 交易数据
            rule_types: 要验证的规则类型列表，如果为None则验证所有规则

        Returns:
            Dict[str, Any]: 验证结果汇总
        """
        results = {
            'overall_passed': True,
            'trade_data': trade_data,
            'rule_results': {},
            'failed_rules': [],
            'passed_rules': []
        }

        if rule_types is None:
            rule_types = list(self.rules.keys())

        for rule_type in rule_types:
            if rule_type not in self.rules:
                logger.warning(f"未知的规则类型: {rule_type}")
                continue

            rule = self.rules[rule_type]
            if not rule.is_enabled():
                continue

            rule_result = rule.validate(trade_data)
            results['rule_results'][rule_type.value] = rule_result

            if rule_result['passed']:
                results['passed_rules'].append(rule_type.value)
            else:
                results['failed_rules'].append(rule_type.value)
                results['overall_passed'] = False

        return results

    def get_rule(self, rule_type: TradingRuleType) -> Optional[TradingRule]:
        """
        获取指定规则

        Args:
            rule_type: 规则类型

        Returns:
            Optional[TradingRule]: 规则实例，如果不存在则返回None
        """
        return self.rules.get(rule_type)

    def update_rule_config(self, rule_type: TradingRuleType, new_config: Dict[str, Any]) -> bool:
        """
        更新规则配置

        Args:
            rule_type: 规则类型
            new_config: 新配置

        Returns:
            bool: 更新是否成功
        """
        if rule_type not in self.rules:
            logger.error(f"规则不存在: {rule_type}")
            return False

        return self.rules[rule_type].update_config(new_config)

    def get_all_rules_status(self) -> Dict[str, Any]:
        """
        获取所有规则状态

        Returns:
            Dict[str, Any]: 规则状态信息
        """
        status = {}
        for rule_type, rule in self.rules.items():
            status[rule_type.value] = {
                'enabled': rule.is_enabled(),
                'description': rule.get_description(),
                'config': rule.config
            }
        return status
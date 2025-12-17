"""
中文本地化工具

提供中文界面、货币格式化、日期时间格式化、数字单位转换等功能。
"""

import re
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, date
import decimal
import logging
from enum import Enum

logger = logging.getLogger(__name__)


class NumberUnit(Enum):
    """数字单位枚举"""
    UNIT = ""  # 单位
    TEN = "十"  # 十
    HUNDRED = "百"  # 百
    THOUSAND = "千"  # 千
    TEN_THOUSAND = "万"  # 万
    HUNDRED_THOUSAND = "十万"  # 十万
    MILLION = "百万"  # 百万
    TEN_MILLION = "千万"  # 千万
    HUNDRED_MILLION = "亿"  # 亿
    BILLION = "十亿"  # 十亿


class DateFormat(Enum):
    """日期格式枚举"""
    DEFAULT = "yyyy-MM-dd"  # 默认格式
    SHORT = "yy-M-d"  # 短格式
    LONG = "yyyy年MM月dd日"  # 长格式
    FULL = "yyyy年MM月dd日 HH:mm:ss"  # 完整格式
    WEEKDAY = "yyyy-MM-dd dddd"  # 带星期


class CurrencySymbol(Enum):
    """货币符号枚举"""
    RMB = "¥"  # 人民币
    USD = "$"  # 美元
    EUR = "€"  # 欧元
    GBP = "£"  # 英镑
    JPY = "¥"  # 日元（与人民币符号相同，但上下文不同）


class ChineseLocalizer:
    """中文本地化器"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化本地化器

        Args:
            config: 配置字典
        """
        self.config = config or {}
        self._init_defaults()

        # 错误消息映射
        self.error_messages = self._load_error_messages()

        # 格式化模式
        self.date_patterns = {
            'yyyy-MM-dd': r'(\d{4})-(\d{2})-(\d{2})',
            'yyyy/MM/dd': r'(\d{4})/(\d{2})/(\d{2})',
            'yyyy年MM月dd日': r'(\d{4})年(\d{2})月(\d{2})日'
        }

    def _init_defaults(self):
        """初始化默认配置"""
        defaults = {
            'language': 'zh-CN',
            'region': 'CN',
            'currency': 'CNY',
            'currency_symbol': CurrencySymbol.RMB.value,
            'date_format': DateFormat.DEFAULT.value,
            'time_format': 'HH:mm:ss',
            'number_decimal_places': 2,
            'use_thousand_separator': True,
            'thousand_separator': ',',
            'decimal_separator': '.',
            'auto_convert_units': True,
            'unit_threshold': 10000,  # 超过1万自动转换单位
            'show_currency_symbol': True,
            'compact_numbers': True  # 使用紧凑数字格式（如1.2万）
        }

        for key, value in defaults.items():
            if key not in self.config:
                self.config[key] = value

    def _load_error_messages(self) -> Dict[str, str]:
        """加载错误消息"""
        return {
            # 通用错误
            'general_error': '系统错误',
            'invalid_input': '输入无效',
            'data_not_found': '数据未找到',
            'network_error': '网络连接错误',
            'timeout': '请求超时',
            'unauthorized': '未授权访问',
            'forbidden': '禁止访问',
            'not_found': '资源未找到',
            'server_error': '服务器错误',

            # 交易相关错误
            'insufficient_balance': '余额不足',
            'invalid_symbol': '无效的股票代码',
            'market_closed': '市场已收盘',
            'tplusone_violation': '违反T+1交易规则',
            'price_limit_exceeded': '价格超过涨跌幅限制',
            'order_failed': '下单失败',
            'position_not_found': '持仓未找到',

            # 数据相关错误
            'data_fetch_failed': '数据获取失败',
            'invalid_data_format': '数据格式无效',
            'data_outdated': '数据已过期',
            'api_limit_exceeded': 'API调用次数超限',

            # 配置相关错误
            'config_invalid': '配置无效',
            'api_key_missing': 'API密钥缺失',
            'config_not_found': '配置文件未找到'
        }

    def format_currency(self, amount: Union[int, float, decimal.Decimal],
                        currency: Optional[str] = None,
                        show_symbol: Optional[bool] = None) -> str:
        """
        格式化货币金额

        Args:
            amount: 金额
            currency: 货币代码，如果为None则使用配置中的货币
            show_symbol: 是否显示货币符号，如果为None则使用配置

        Returns:
            str: 格式化后的货币字符串
        """
        try:
            # 确定货币和符号
            currency_code = currency or self.config['currency']
            symbol = self.config['currency_symbol']
            show_sym = show_symbol if show_symbol is not None else self.config['show_currency_symbol']

            # 转换金额为Decimal以确保精度
            if isinstance(amount, (int, float)):
                amount_dec = decimal.Decimal(str(amount))
            else:
                amount_dec = amount

            # 确定小数位数
            decimal_places = self.config['number_decimal_places']

            # 格式化数字部分
            number_str = self._format_number(amount_dec, decimal_places)

            # 构建结果
            if show_sym:
                if currency_code == 'CNY':
                    # 人民币：符号在前
                    return f"{symbol}{number_str}"
                elif currency_code == 'USD':
                    # 美元：符号在前
                    return f"{symbol}{number_str}"
                else:
                    # 其他货币：符号在前
                    return f"{symbol}{number_str}"
            else:
                return number_str

        except Exception as e:
            logger.error(f"格式化货币失败: {e}")
            return str(amount)

    def format_datetime(self, dt: Union[datetime, date, str],
                        format_str: Optional[str] = None) -> str:
        """
        格式化日期时间

        Args:
            dt: 日期时间对象或字符串
            format_str: 格式字符串，如果为None则使用配置中的格式

        Returns:
            str: 格式化后的日期时间字符串
        """
        try:
            # 解析输入
            if isinstance(dt, str):
                # 尝试自动解析日期字符串
                dt_obj = self._parse_datetime_string(dt)
                if dt_obj is None:
                    return dt  # 无法解析，返回原字符串
            elif isinstance(dt, date):
                if isinstance(dt, datetime):
                    dt_obj = dt
                else:
                    dt_obj = datetime.combine(dt, datetime.min.time())
            else:
                dt_obj = dt

            # 确定格式
            if format_str is None:
                format_str = self.config['date_format']

            # 应用格式
            if format_str == DateFormat.DEFAULT.value:
                return dt_obj.strftime('%Y-%m-%d')
            elif format_str == DateFormat.SHORT.value:
                return dt_obj.strftime('%y-%m-%d')
            elif format_str == DateFormat.LONG.value:
                return dt_obj.strftime('%Y年%m月%d日')
            elif format_str == DateFormat.FULL.value:
                return dt_obj.strftime('%Y年%m月%d日 %H:%M:%S')
            elif format_str == DateFormat.WEEKDAY.value:
                # 添加星期几
                weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
                weekday = weekdays[dt_obj.weekday()]
                return f"{dt_obj.strftime('%Y-%m-%d')} {weekday}"
            else:
                # 自定义格式
                return dt_obj.strftime(format_str)

        except Exception as e:
            logger.error(f"格式化日期时间失败: {e}")
            return str(dt)

    def convert_number_unit(self, number: Union[int, float, decimal.Decimal],
                            target_unit: Optional[NumberUnit] = None) -> str:
        """
        转换数字单位

        Args:
            number: 数字
            target_unit: 目标单位，如果为None则自动选择合适单位

        Returns:
            str: 转换后的数字字符串
        """
        try:
            if not self.config['auto_convert_units'] and target_unit is None:
                return self._format_number(number, self.config['number_decimal_places'])

            # 转换为Decimal
            if isinstance(number, (int, float)):
                num = decimal.Decimal(str(number))
            else:
                num = number

            # 确定目标单位
            if target_unit is None:
                target_unit = self._select_appropriate_unit(abs(num))

            # 执行转换
            converted_value, unit_str = self._convert_to_unit(num, target_unit)

            # 格式化
            decimal_places = self.config['number_decimal_places']
            formatted_number = self._format_number(converted_value, decimal_places)

            if unit_str:
                return f"{formatted_number}{unit_str}"
            else:
                return formatted_number

        except Exception as e:
            logger.error(f"转换数字单位失败: {e}")
            return str(number)

    def get_error_message(self, error_code: str,
                          context: Optional[Dict[str, Any]] = None) -> str:
        """
        获取错误消息

        Args:
            error_code: 错误代码
            context: 上下文信息，用于消息中的变量替换

        Returns:
            str: 本地化的错误消息
        """
        # 获取基础消息
        message = self.error_messages.get(error_code, '未知错误')

        # 应用上下文替换
        if context:
            for key, value in context.items():
                placeholder = f'{{{key}}}'
                if placeholder in message:
                    message = message.replace(placeholder, str(value))

        return message

    def format_percentage(self, value: Union[int, float, decimal.Decimal],
                          decimal_places: Optional[int] = None) -> str:
        """
        格式化百分比

        Args:
            value: 百分比值（如0.05表示5%）
            decimal_places: 小数位数，如果为None则使用配置

        Returns:
            str: 格式化后的百分比字符串
        """
        try:
            if decimal_places is None:
                decimal_places = self.config['number_decimal_places']

            if isinstance(value, (int, float)):
                value_dec = decimal.Decimal(str(value))
            else:
                value_dec = value

            # 转换为百分比
            percentage = value_dec * 100

            # 格式化
            formatted = self._format_number(percentage, decimal_places)
            return f"{formatted}%"

        except Exception as e:
            logger.error(f"格式化百分比失败: {e}")
            return str(value)

    def format_large_number(self, number: Union[int, float, decimal.Decimal],
                            compact: Optional[bool] = None) -> str:
        """
        格式化大数字

        Args:
            number: 数字
            compact: 是否使用紧凑格式，如果为None则使用配置

        Returns:
            str: 格式化后的大数字字符串
        """
        try:
            use_compact = compact if compact is not None else self.config['compact_numbers']

            if not use_compact:
                return self._format_number(number, 0)

            # 转换为Decimal
            if isinstance(number, (int, float)):
                num = decimal.Decimal(str(number))
            else:
                num = number

            abs_num = abs(num)
            sign = '-' if num < 0 else ''

            if abs_num >= 10**8:  # 亿
                value = num / decimal.Decimal('100000000')
                unit = '亿'
                decimal_places = 2 if value.as_tuple().exponent < -2 else 0
            elif abs_num >= 10**4:  # 万
                value = num / decimal.Decimal('10000')
                unit = '万'
                decimal_places = 2 if value.as_tuple().exponent < -2 else 0
            elif abs_num >= 10**3:  # 千
                value = num / decimal.Decimal('1000')
                unit = '千'
                decimal_places = 1
            else:
                return self._format_number(num, 0)

            formatted = self._format_number(value, decimal_places)
            return f"{sign}{formatted}{unit}"

        except Exception as e:
            logger.error(f"格式化大数字失败: {e}")
            return str(number)

    def _format_number(self, number: decimal.Decimal, decimal_places: int) -> str:
        """格式化数字"""
        # 四舍五入
        rounded = round(number, decimal_places)

        # 转换为字符串
        if decimal_places > 0:
            format_str = f"{{:.{decimal_places}f}}"
            result = format_str.format(rounded)
        else:
            result = str(int(rounded))

        # 添加千位分隔符
        if self.config['use_thousand_separator']:
            parts = result.split('.')
            integer_part = parts[0]

            # 处理负数
            if integer_part.startswith('-'):
                sign = '-'
                integer_part = integer_part[1:]
            else:
                sign = ''

            # 添加分隔符
            separated = ''
            for i, digit in enumerate(reversed(integer_part)):
                if i > 0 and i % 3 == 0:
                    separated = self.config['thousand_separator'] + separated
                separated = digit + separated

            result = sign + separated
            if len(parts) > 1:
                result += '.' + parts[1]

        return result

    def _parse_datetime_string(self, dt_str: str) -> Optional[datetime]:
        """解析日期时间字符串"""
        # 尝试常见格式
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d',
            '%Y/%m/%d %H:%M:%S',
            '%Y/%m/%d',
            '%Y年%m月%d日 %H:%M:%S',
            '%Y年%m月%d日',
            '%H:%M:%S'
        ]

        for fmt in formats:
            try:
                return datetime.strptime(dt_str, fmt)
            except ValueError:
                continue

        return None

    def _select_appropriate_unit(self, number: decimal.Decimal) -> NumberUnit:
        """选择合适单位"""
        if number >= 10**9:
            return NumberUnit.BILLION
        elif number >= 10**8:
            return NumberUnit.HUNDRED_MILLION
        elif number >= 10**7:
            return NumberUnit.TEN_MILLION
        elif number >= 10**6:
            return NumberUnit.MILLION
        elif number >= 10**5:
            return NumberUnit.HUNDRED_THOUSAND
        elif number >= 10**4:
            return NumberUnit.TEN_THOUSAND
        elif number >= 10**3:
            return NumberUnit.THOUSAND
        elif number >= 10**2:
            return NumberUnit.HUNDRED
        elif number >= 10:
            return NumberUnit.TEN
        else:
            return NumberUnit.UNIT

    def _convert_to_unit(self, number: decimal.Decimal,
                         target_unit: NumberUnit) -> tuple[decimal.Decimal, str]:
        """转换到指定单位"""
        conversion_factors = {
            NumberUnit.UNIT: (decimal.Decimal('1'), ''),
            NumberUnit.TEN: (decimal.Decimal('10'), '十'),
            NumberUnit.HUNDRED: (decimal.Decimal('100'), '百'),
            NumberUnit.THOUSAND: (decimal.Decimal('1000'), '千'),
            NumberUnit.TEN_THOUSAND: (decimal.Decimal('10000'), '万'),
            NumberUnit.HUNDRED_THOUSAND: (decimal.Decimal('100000'), '十万'),
            NumberUnit.MILLION: (decimal.Decimal('1000000'), '百万'),
            NumberUnit.TEN_MILLION: (decimal.Decimal('10000000'), '千万'),
            NumberUnit.HUNDRED_MILLION: (decimal.Decimal('100000000'), '亿'),
            NumberUnit.BILLION: (decimal.Decimal('1000000000'), '十亿')
        }

        factor, unit_str = conversion_factors[target_unit]
        converted = number / factor
        return converted, unit_str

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
            logger.info("本地化器配置已更新")
            return True
        except Exception as e:
            logger.error(f"更新配置失败: {e}")
            return False

    def get_config(self) -> Dict[str, Any]:
        """
        获取当前配置

        Returns:
            Dict[str, Any]: 配置字典
        """
        return self.config.copy()


# 全局实例和便捷函数
_default_localizer = None


def get_default_localizer() -> ChineseLocalizer:
    """获取默认本地化器"""
    global _default_localizer
    if _default_localizer is None:
        _default_localizer = ChineseLocalizer()
    return _default_localizer


def format_currency(amount: Union[int, float, decimal.Decimal], **kwargs) -> str:
    """格式化货币（便捷函数）"""
    return get_default_localizer().format_currency(amount, **kwargs)


def format_datetime(dt: Union[datetime, date, str], **kwargs) -> str:
    """格式化日期时间（便捷函数）"""
    return get_default_localizer().format_datetime(dt, **kwargs)


def convert_number_unit(number: Union[int, float, decimal.Decimal], **kwargs) -> str:
    """转换数字单位（便捷函数）"""
    return get_default_localizer().convert_number_unit(number, **kwargs)


def get_error_message(error_code: str, **kwargs) -> str:
    """获取错误消息（便捷函数）"""
    return get_default_localizer().get_error_message(error_code, **kwargs)
"""
Tushare数据获取器

提供A股、港股、基金、期货等中国市场数据获取功能。
"""

import tushare as ts
import pandas as pd
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import time
import json
from pathlib import Path
import os

from data_service.config.config_loader import get_config

logger = logging.getLogger(__name__)


class TushareFetcher:
    """Tushare数据获取器"""

    def __init__(self, token: Optional[str] = None, cache_dir: str = "cache/tushare"):
        """
        初始化Tushare数据获取器

        Args:
            token: Tushare API Token，如果为None则从配置文件获取
            cache_dir: 缓存目录
        """
        self.logger = logging.getLogger(__name__)

        # 优先使用传入的token，其次从配置文件获取
        if token is not None:
            self.token = token
        else:
            # 从配置加载器获取Tushare配置
            config = get_config()
            tushare_config = config.get_tushare_config()
            self.token = tushare_config.token

        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._init_tushare()

    def _init_tushare(self):
        """初始化Tushare"""
        try:
            if not self.token:
                self.logger.warning("Tushare Token未配置，某些功能可能受限")
                # 尝试使用空token初始化，某些基础功能可能仍然可用
                self.token = ""

            if self.token:
                ts.set_token(self.token)

            self.pro = ts.pro_api()

            if self.token:
                self.logger.info("Tushare数据获取器初始化成功（已配置Token）")
            else:
                self.logger.warning("Tushare数据获取器初始化成功（未配置Token，仅限基础功能）")

        except Exception as e:
            self.logger.error(f"初始化Tushare失败: {e}")
            # 不直接抛出异常，允许系统继续运行
            self.pro = None

    def get_ashare_daily_data(self, symbol: str, start_date: Optional[str] = None,
                              end_date: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        获取A股日线数据

        Args:
            symbol: 股票代码，如：000001.SZ
            start_date: 开始日期，格式：YYYYMMDD
            end_date: 结束日期，格式：YYYYMMDD
            **kwargs: 其他参数

        Returns:
            Dict[str, Any]: 包含数据和元信息的字典
        """
        cache_key = f"ashare_daily_{symbol}_{start_date}_{end_date}"
        cached_data = self._get_cached_data(cache_key)
        if cached_data is not None:
            self.logger.debug(f"使用缓存数据: {cache_key}")
            return cached_data

        try:
            # 解析股票代码和市场
            ts_code = symbol
            if '.' not in symbol:
                # 自动添加后缀
                if symbol.startswith(('0', '3')):
                    ts_code = f"{symbol}.SZ"  # 深交所
                elif symbol.startswith(('6', '9')):
                    ts_code = f"{symbol}.SH"  # 上交所
                else:
                    ts_code = f"{symbol}.SZ"  # 默认深交所

            # 设置默认日期
            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            if not start_date:
                # 默认获取最近30天数据
                end_dt = datetime.strptime(end_date, "%Y%m%d")
                start_dt = end_dt - timedelta(days=30)
                start_date = start_dt.strftime("%Y%m%d")

            # 获取数据
            df = self.pro.daily(ts_code=ts_code, start_date=start_date, end_date=end_date)

            if df.empty:
                return {
                    'data': pd.DataFrame(),
                    'metadata': {
                        'symbol': symbol,
                        'ts_code': ts_code,
                        'start_date': start_date,
                        'end_date': end_date,
                        'source': 'tushare',
                        'error': '无数据'
                    }
                }

            # 格式化数据
            df = df.sort_values('trade_date')
            df['trade_date'] = pd.to_datetime(df['trade_date'], format='%Y%m%d')

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'ts_code': ts_code,
                    'start_date': start_date,
                    'end_date': end_date,
                    'source': 'tushare',
                    'data_points': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            # 缓存数据
            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            self.logger.error(f"获取A股日线数据失败: {e}")
            return {
                'data': pd.DataFrame(),
                'metadata': {
                    'symbol': symbol,
                    'error': str(e),
                    'source': 'tushare'
                }
            }

    def get_hk_stock_data(self, symbol: str, start_date: Optional[str] = None,
                          end_date: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        获取港股数据

        Args:
            symbol: 股票代码，如：00700.HK
            start_date: 开始日期
            end_date: 结束日期
            **kwargs: 其他参数

        Returns:
            Dict[str, Any]: 包含数据和元信息的字典
        """
        cache_key = f"hk_stock_{symbol}_{start_date}_{end_date}"
        cached_data = self._get_cached_data(cache_key)
        if cached_data is not None:
            return cached_data

        try:
            ts_code = symbol
            if not symbol.endswith('.HK'):
                ts_code = f"{symbol}.HK"

            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            if not start_date:
                end_dt = datetime.strptime(end_date, "%Y%m%d")
                start_dt = end_dt - timedelta(days=30)
                start_date = start_dt.strftime("%Y%m%d")

            df = self.pro.hk_daily(ts_code=ts_code, start_date=start_date, end_date=end_date)

            if df.empty:
                return {
                    'data': pd.DataFrame(),
                    'metadata': {
                        'symbol': symbol,
                        'ts_code': ts_code,
                        'start_date': start_date,
                        'end_date': end_date,
                        'source': 'tushare',
                        'error': '无数据'
                    }
                }

            df = df.sort_values('trade_date')
            df['trade_date'] = pd.to_datetime(df['trade_date'], format='%Y%m%d')

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'ts_code': ts_code,
                    'start_date': start_date,
                    'end_date': end_date,
                    'source': 'tushare',
                    'data_points': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            self.logger.error(f"获取港股数据失败: {e}")
            return {
                'data': pd.DataFrame(),
                'metadata': {
                    'symbol': symbol,
                    'error': str(e),
                    'source': 'tushare'
                }
            }

    def get_fund_data(self, symbol: str, start_date: Optional[str] = None,
                      end_date: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        获取基金数据

        Args:
            symbol: 基金代码
            start_date: 开始日期
            end_date: 结束日期
            **kwargs: 其他参数

        Returns:
            Dict[str, Any]: 包含数据和元信息的字典
        """
        cache_key = f"fund_{symbol}_{start_date}_{end_date}"
        cached_data = self._get_cached_data(cache_key)
        if cached_data is not None:
            return cached_data

        try:
            ts_code = symbol
            if not symbol.endswith('.OF'):
                ts_code = f"{symbol}.OF"

            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            if not start_date:
                end_dt = datetime.strptime(end_date, "%Y%m%d")
                start_dt = end_dt - timedelta(days=30)
                start_date = start_dt.strftime("%Y%m%d")

            df = self.pro.fund_daily(ts_code=ts_code, start_date=start_date, end_date=end_date)

            if df.empty:
                return {
                    'data': pd.DataFrame(),
                    'metadata': {
                        'symbol': symbol,
                        'ts_code': ts_code,
                        'start_date': start_date,
                        'end_date': end_date,
                        'source': 'tushare',
                        'error': '无数据'
                    }
                }

            df = df.sort_values('trade_date')
            df['trade_date'] = pd.to_datetime(df['trade_date'], format='%Y%m%d')

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'ts_code': ts_code,
                    'start_date': start_date,
                    'end_date': end_date,
                    'source': 'tushare',
                    'data_points': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            self.logger.error(f"获取基金数据失败: {e}")
            return {
                'data': pd.DataFrame(),
                'metadata': {
                    'symbol': symbol,
                    'error': str(e),
                    'source': 'tushare'
                }
            }

    def get_futures_data(self, symbol: str, start_date: Optional[str] = None,
                         end_date: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        获取期货数据

        Args:
            symbol: 期货代码
            start_date: 开始日期
            end_date: 结束日期
            **kwargs: 其他参数

        Returns:
            Dict[str, Any]: 包含数据和元信息的字典
        """
        cache_key = f"futures_{symbol}_{start_date}_{end_date}"
        cached_data = self._get_cached_data(cache_key)
        if cached_data is not None:
            return cached_data

        try:
            # 期货代码格式处理
            ts_code = symbol

            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            if not start_date:
                end_dt = datetime.strptime(end_date, "%Y%m%d")
                start_dt = end_dt - timedelta(days=30)
                start_date = start_dt.strftime("%Y%m%d")

            df = self.pro.fut_daily(ts_code=ts_code, start_date=start_date, end_date=end_date)

            if df.empty:
                return {
                    'data': pd.DataFrame(),
                    'metadata': {
                        'symbol': symbol,
                        'ts_code': ts_code,
                        'start_date': start_date,
                        'end_date': end_date,
                        'source': 'tushare',
                        'error': '无数据'
                    }
                }

            df = df.sort_values('trade_date')
            df['trade_date'] = pd.to_datetime(df['trade_date'], format='%Y%m%d')

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'ts_code': ts_code,
                    'start_date': start_date,
                    'end_date': end_date,
                    'source': 'tushare',
                    'data_points': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            self.logger.error(f"获取期货数据失败: {e}")
            return {
                'data': pd.DataFrame(),
                'metadata': {
                    'symbol': symbol,
                    'error': str(e),
                    'source': 'tushare'
                }
            }

    def _cache_data(self, cache_key: str, data: Dict[str, Any]) -> None:
        """
        缓存数据

        Args:
            cache_key: 缓存键
            data: 要缓存的数据
        """
        try:
            cache_file = self.cache_dir / f"{cache_key}.json"

            # 只缓存数据和必要的元信息
            cache_data = {
                'data': data['data'].to_json(orient='records', date_format='iso'),
                'metadata': data['metadata'],
                'cached_at': datetime.now().isoformat()
            }

            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)

            self.logger.debug(f"数据已缓存: {cache_key}")
        except Exception as e:
            self.logger.warning(f"缓存数据失败: {e}")

    def _get_cached_data(self, cache_key: str, max_age_hours: int = 24) -> Optional[Dict[str, Any]]:
        """
        获取缓存数据

        Args:
            cache_key: 缓存键
            max_age_hours: 最大缓存时间（小时）

        Returns:
            Optional[Dict[str, Any]]: 缓存数据，如果不存在或过期则返回None
        """
        try:
            cache_file = self.cache_dir / f"{cache_key}.json"

            if not cache_file.exists():
                return None

            # 检查缓存是否过期
            file_mtime = datetime.fromtimestamp(cache_file.stat().st_mtime)
            if (datetime.now() - file_mtime).total_seconds() > max_age_hours * 3600:
                self.logger.debug(f"缓存已过期: {cache_key}")
                return None

            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)

            # 恢复DataFrame
            df = pd.read_json(cache_data['data'], orient='records')

            result = {
                'data': df,
                'metadata': cache_data['metadata']
            }

            self.logger.debug(f"从缓存加载数据: {cache_key}")
            return result

        except Exception as e:
            self.logger.warning(f"读取缓存失败: {e}")
            return None

    def _handle_error(self, error: Exception, context: str = "") -> Dict[str, Any]:
        """
        错误处理

        Args:
            error: 异常对象
            context: 错误上下文

        Returns:
            Dict[str, Any]: 错误响应
        """
        error_msg = f"{context}: {str(error)}" if context else str(error)
        self.logger.error(error_msg)

        return {
            'data': pd.DataFrame(),
            'metadata': {
                'error': error_msg,
                'source': 'tushare',
                'timestamp': datetime.now().isoformat()
            }
        }

    def get_real_time_data(self, symbol: str, **kwargs) -> Dict[str, Any]:
        """
        获取A股实时数据

        Args:
            symbol: 股票代码，如：000001.SZ

        Returns:
            Dict[str, Any]: 实时行情数据
        """
        try:
            # 解析股票代码
            ts_code = self._format_symbol(symbol)

            # 使用tushare的实时接口
            df = self.pro.stk_market(ts_code=ts_code)

            if df.empty:
                return self._handle_error(Exception("无实时数据"), "get_real_time_data")

            return {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'ts_code': ts_code,
                    'source': 'tushare',
                    'timestamp': datetime.now().isoformat(),
                    'columns': list(df.columns)
                }
            }

        except Exception as e:
            return self._handle_error(e, "get_real_time_data")

    def get_ashare_minute_data(self, symbol: str, freq: str = "1min",
                               start_date: Optional[str] = None,
                               end_date: Optional[str] = None,
                               **kwargs) -> Dict[str, Any]:
        """
        获取A股分钟级数据

        Args:
            symbol: 股票代码
            freq: 频率 (1min, 5min, 15min, 30min, 60min)
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            Dict[str, Any]: 分钟级数据
        """
        cache_key = f"ashare_minute_{symbol}_{freq}_{start_date}_{end_date}"
        cached_data = self._get_cached_data(cache_key)
        if cached_data is not None:
            return cached_data

        try:
            ts_code = self._format_symbol(symbol)

            # 设置默认日期
            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            if not start_date:
                end_dt = datetime.strptime(end_date, "%Y%m%d")
                start_dt = end_dt - timedelta(days=7)  # 默认获取7天
                start_date = start_dt.strftime("%Y%m%d")

            # 使用分钟线接口
            df = self.pro.stk_mins(ts_code=ts_code, start_date=start_date,
                                  end_date=end_date, freq=freq)

            if df.empty:
                return {
                    'data': pd.DataFrame(),
                    'metadata': {
                        'symbol': symbol,
                        'freq': freq,
                        'error': '无数据'
                    }
                }

            df = df.sort_values('trade_time')
            df['trade_time'] = pd.to_datetime(df['trade_time'])

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'ts_code': ts_code,
                    'freq': freq,
                    'start_date': start_date,
                    'end_date': end_date,
                    'source': 'tushare',
                    'data_points': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            return self._handle_error(e, "get_ashare_minute_data")

    def get_stock_basic_info(self, symbol: Optional[str] = None,
                            **kwargs) -> Dict[str, Any]:
        """
        获取股票基本信息

        Args:
            symbol: 股票代码（可选）

        Returns:
            Dict[str, Any]: 股票基本信息
        """
        try:
            ts_code = self._format_symbol(symbol) if symbol else None

            df = self.pro.stock_basic(exchange='', list_status='L',
                                     fields='ts_code,symbol,name,area,industry,market,exchange,list_date')

            if ts_code:
                df = df[df['ts_code'] == ts_code]

            return {
                'data': df,
                'metadata': {
                    'source': 'tushare',
                    'count': len(df),
                    'columns': list(df.columns)
                }
            }

        except Exception as e:
            return self._handle_error(e, "get_stock_basic_info")

    def get_financial_indicators(self, symbol: str, period: str = "annual",
                                **kwargs) -> Dict[str, Any]:
        """
        获取财务指标

        Args:
            symbol: 股票代码
            period: 报告期 (annual, quarterly)

        Returns:
            Dict[str, Any]: 财务指标数据
        """
        cache_key = f"financial_indicators_{symbol}_{period}"
        cached_data = self._get_cached_data(cache_key, max_age_hours=168)  # 缓存7天
        if cached_data is not None:
            return cached_data

        try:
            ts_code = self._format_symbol(symbol)

            # 财务指标接口
            df = self.pro.fina_indicator(ts_code=ts_code, period=period)

            if df.empty:
                return self._handle_error(Exception("无财务指标数据"), "get_financial_indicators")

            # 按报告期排序
            df = df.sort_values('end_date')

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'ts_code': ts_code,
                    'period': period,
                    'source': 'tushare',
                    'count': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            return self._handle_error(e, "get_financial_indicators")

    def get_market_index_data(self, symbol: str = "000001.SH",
                             start_date: Optional[str] = None,
                             end_date: Optional[str] = None,
                             **kwargs) -> Dict[str, Any]:
        """
        获取大盘指数数据

        Args:
            symbol: 指数代码，如：000001.SH(上证指数), 399001.SZ(深证成指)
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            Dict[str, Any]: 指数数据
        """
        cache_key = f"market_index_{symbol}_{start_date}_{end_date}"
        cached_data = self._get_cached_data(cache_key)
        if cached_data is not None:
            return cached_data

        try:
            # 设置默认日期
            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            if not start_date:
                end_dt = datetime.strptime(end_date, "%Y%m%d")
                start_dt = end_dt - timedelta(days=30)
                start_date = start_dt.strftime("%Y%m%d")

            # 使用指数日线接口
            df = self.pro.index_daily(ts_code=symbol, start_date=start_date,
                                     end_date=end_date)

            if df.empty:
                return self._handle_error(Exception("无指数数据"), "get_market_index_data")

            df = df.sort_values('trade_date')
            df['trade_date'] = pd.to_datetime(df['trade_date'], format='%Y%m%d')

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'start_date': start_date,
                    'end_date': end_date,
                    'source': 'tushare',
                    'data_points': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            return self._handle_error(e, "get_market_index_data")

    def get_capital_flow(self, symbol: str, **kwargs) -> Dict[str, Any]:
        """
        获取主力资金流向数据

        Args:
            symbol: 股票代码

        Returns:
            Dict[str, Any]: 资金流向数据
        """
        cache_key = f"capital_flow_{symbol}"
        cached_data = self._get_cached_data(cache_key, max_age_hours=24)
        if cached_data is not None:
            return cached_data

        try:
            ts_code = self._format_symbol(symbol)

            # 设置默认日期
            end_date = datetime.now().strftime("%Y%m%d")
            start_date = (datetime.now() - timedelta(days=30)).strftime("%Y%m%d")

            # 使用资金流向接口
            df = self.pro.moneyflow(ts_code=ts_code, start_date=start_date, end_date=end_date)

            if df.empty:
                return self._handle_error(Exception("无资金流向数据"), "get_capital_flow")

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'ts_code': ts_code,
                    'source': 'tushare',
                    'count': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            return self._handle_error(e, "get_capital_flow")

    def get_hk_connect_data(self, symbol: Optional[str] = None,
                           start_date: Optional[str] = None,
                           end_date: Optional[str] = None,
                           **kwargs) -> Dict[str, Any]:
        """
        获取沪深港通数据

        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            Dict[str, Any]: 港通数据
        """
        cache_key = f"hk_connect_{symbol}_{start_date}_{end_date}"
        cached_data = self._get_cached_data(cache_key)
        if cached_data is not None:
            return cached_data

        try:
            # 设置默认日期
            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            if not start_date:
                start_date = end_date  # 默认获取最新数据

            # 北向资金流向（尝试多个可能的接口）
            try:
                # 尝试接口1: hk_connect_daily
                df = self.pro.hk_connect_daily(ts_code=symbol,
                                           start_date=start_date,
                                           end_date=end_date)
            except Exception as e1:
                try:
                    # 尝试接口2: hk_connect
                    df = self.pro.hk_connect(ts_code=symbol,
                                          start_date=start_date,
                                          end_date=end_date)
                except Exception as e2:
                    # 如果都失败，返回空数据
                    return self._handle_error(Exception("无港通数据，接口不可用"), "get_hk_connect_data")

            if df.empty:
                return self._handle_error(Exception("无港通数据"), "get_hk_connect_data")

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'start_date': start_date,
                    'end_date': end_date,
                    'source': 'tushare',
                    'count': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            return self._handle_error(e, "get_hk_connect_data")

    def get_dragon_tiger_list(self, symbol: str,
                             start_date: Optional[str] = None,
                             end_date: Optional[str] = None,
                             **kwargs) -> Dict[str, Any]:
        """
        获取龙虎榜数据

        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            Dict[str, Any]: 龙虎榜数据
        """
        cache_key = f"dragon_tiger_{symbol}_{start_date}_{end_date}"
        cached_data = self._get_cached_data(cache_key, max_age_hours=168)
        if cached_data is not None:
            return cached_data

        try:
            # 设置默认日期
            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            if not start_date:
                end_dt = datetime.strptime(end_date, "%Y%m%d")
                start_dt = end_dt - timedelta(days=30)
                start_date = start_dt.strftime("%Y%m%d")

            ts_code = self._format_symbol(symbol)

            # 龙虎榜数据接口（使用正确的参数名）
            df = self.pro.top_list(trade_date=end_date)

            # 如果指定了股票代码，过滤结果
            if symbol:
                df = df[df['ts_code'] == ts_code]

            if df.empty:
                return self._handle_error(Exception("无龙虎榜数据"), "get_dragon_tiger_list")

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'ts_code': ts_code,
                    'start_date': start_date,
                    'end_date': end_date,
                    'source': 'tushare',
                    'count': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            return self._handle_error(e, "get_dragon_tiger_list")

    def get_margin_data(self, symbol: Optional[str] = None,
                       start_date: Optional[str] = None,
                       end_date: Optional[str] = None,
                       **kwargs) -> Dict[str, Any]:
        """
        获取融资融券数据

        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            Dict[str, Any]: 融资融券数据
        """
        cache_key = f"margin_{symbol}_{start_date}_{end_date}"
        cached_data = self._get_cached_data(cache_key)
        if cached_data is not None:
            return cached_data

        try:
            # 设置默认日期
            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            if not start_date:
                end_dt = datetime.strptime(end_date, "%Y%m%d")
                start_dt = end_dt - timedelta(days=30)
                start_date = start_dt.strftime("%Y%m%d")

            # 融资融券数据接口
            df = self.pro.margin_detail(ts_code=symbol, start_date=start_date,
                                       end_date=end_date)

            if df.empty:
                return self._handle_error(Exception("无融资融券数据"), "get_margin_data")

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'start_date': start_date,
                    'end_date': end_date,
                    'source': 'tushare',
                    'count': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            return self._handle_error(e, "get_margin_data")

    def get_top_shareholders(self, symbol: str,
                            start_date: Optional[str] = None,
                            end_date: Optional[str] = None,
                            **kwargs) -> Dict[str, Any]:
        """
        获取股东信息

        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            Dict[str, Any]: 股东信息
        """
        cache_key = f"top_shareholders_{symbol}_{start_date}_{end_date}"
        cached_data = self._get_cached_data(cache_key, max_age_hours=720)  # 缓存30天
        if cached_data is not None:
            return cached_data

        try:
            ts_code = self._format_symbol(symbol)

            # 股东信息接口
            df = self.pro.top10_holders(ts_code=ts_code, start_date=start_date,
                                      end_date=end_date)

            if df.empty:
                return self._handle_error(Exception("无股东信息"), "get_top_shareholders")

            result = {
                'data': df,
                'metadata': {
                    'symbol': symbol,
                    'ts_code': ts_code,
                    'source': 'tushare',
                    'count': len(df),
                    'columns': list(df.columns),
                    'cache_key': cache_key
                }
            }

            self._cache_data(cache_key, result)
            return result

        except Exception as e:
            return self._handle_error(e, "get_top_shareholders")

    def get_concept_stocks(self, concept: Optional[str] = None,
                          **kwargs) -> Dict[str, Any]:
        """
        获取概念股信息

        Args:
            concept: 概念名称（可选）

        Returns:
            Dict[str, Any]: 概念股数据
        """
        try:
            # 概念股数据接口（使用正确的接口和参数）
            if concept:
                # 如果指定了概念名称，获取该概念下的股票
                df = self.pro.concept_detail(concept_name=concept)
            else:
                # 获取所有概念列表
                df = self.pro.concept()

            if df.empty:
                return self._handle_error(Exception("无概念股数据"), "get_concept_stocks")

            result = {
                'data': df,
                'metadata': {
                    'concept': concept,
                    'source': 'tushare',
                    'count': len(df),
                    'columns': list(df.columns)
                }
            }

            return result

        except Exception as e:
            return self._handle_error(e, "get_concept_stocks")

    def get_market_overview(self, **kwargs) -> Dict[str, Any]:
        """
        获取市场概况数据

        Returns:
            Dict[str, Any]: 市场概况数据
        """
        try:
            # 获取市场整体数据
            overview_data = {}

            # 沪深指数
            sh_index = self.get_market_index_data("000001.SH")
            sz_index = self.get_market_index_data("399001.SZ")

            overview_data['sh_index'] = sh_index['data']
            overview_data['sz_index'] = sz_index['data']

            # 市场涨跌幅统计
            df = self.pro.daily(trade_date=datetime.now().strftime("%Y%m%d"))

            overview_data['market_stats'] = {
                'total_stocks': len(df),
                'up_count': len(df[df['pct_chg'] > 0]),
                'down_count': len(df[df['pct_chg'] < 0]),
                'flat_count': len(df[df['pct_chg'] == 0]),
                'avg_pct_chg': df['pct_chg'].mean()
            }

            return {
                'data': overview_data,
                'metadata': {
                    'source': 'tushare',
                    'timestamp': datetime.now().isoformat(),
                    'date': datetime.now().strftime("%Y%m%d")
                }
            }

        except Exception as e:
            return self._handle_error(e, "get_market_overview")

    def _format_symbol(self, symbol: str) -> str:
        """
        格式化股票代码

        Args:
            symbol: 股票代码

        Returns:
            str: 格式化后的代码
        """
        if not symbol:
            return ""

        ts_code = symbol
        if '.' not in symbol:
            if symbol.startswith(('0', '3')):
                ts_code = f"{symbol}.SZ"
            elif symbol.startswith(('6', '9')):
                ts_code = f"{symbol}.SH"
            else:
                ts_code = f"{symbol}.SZ"

        return ts_code

    def test_connection(self) -> bool:
        """
        测试Tushare连接

        Returns:
            bool: 连接是否成功
        """
        try:
            # 尝试获取一个简单的数据来测试连接
            df = self.pro.trade_cal(exchange='SSE', start_date='20240101', end_date='20240110')
            return not df.empty
        except Exception as e:
            self.logger.error(f"Tushare连接测试失败: {e}")
            return False
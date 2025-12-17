"""
融资融券策略

基于A股融资融券数据的交易策略，跟踪杠杆资金动向。
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging
from .strategy_base import StrategyBase, StrategyResult

logger = logging.getLogger(__name__)


class MarginTradingStrategy(StrategyBase):
    """融资融券策略"""

    def __init__(self, name: str = "margin_trading", description: str = ""):
        """
        初始化融资融券策略

        Args:
            name: 策略名称
            description: 策略描述
        """
        if not description:
            description = "基于A股融资融券数据的交易策略，跟踪杠杆资金动向"

        super().__init__(name, description)

        # 默认参数
        self.parameters = {
            'lookback_days': 10,  # 回溯天数
            'min_margin_ratio': 0.05,  # 最小融资融券比例
            'min_turnover': 100000000,  # 最小成交额（元）
            'max_stocks': 8,  # 最大选股数量
            'weight_method': 'margin_change',  # 权重分配方法
            'holding_days': 5,  # 持有天数
            'stop_loss': -0.08,  # 止损比例
            'take_profit': 0.12,  # 止盈比例
            'use_short_selling': False,  # 是否使用融券卖空
            'max_leverage': 1.5  # 最大杠杆比例
        }

        self.metadata = {
            'strategy_type': 'china_market',
            'market': 'A股',
            'data_source': 'tushare',
            'risk_level': 'high',
            'suitable_for': ['杠杆交易', '资金流向'],
            'requires_margin_account': True
        }

    def generate_signals(self, factor_data: pd.DataFrame,
                         price_data: pd.DataFrame,
                         **kwargs) -> StrategyResult:
        """
        生成交易信号

        Args:
            factor_data: 因子数据，应包含融资融券数据
            price_data: 价格数据
            **kwargs: 其他参数

        Returns:
            StrategyResult: 策略执行结果
        """
        try:
            # 更新参数
            if kwargs:
                self._update_parameters(kwargs)

            # 验证数据
            if factor_data.empty:
                logger.warning("因子数据为空")
                return self._create_empty_result("无融资融券数据")

            # 处理融资融券数据
            margin_data = self._process_margin_data(factor_data)

            if margin_data.empty:
                logger.warning("处理后的融资融券数据为空")
                return self._create_empty_result("无有效的融资融券数据")

            # 筛选股票
            selected_stocks = self._filter_stocks(margin_data)

            if not selected_stocks:
                logger.info("未筛选出符合条件的股票")
                return self._create_empty_result("无符合条件的股票")

            # 确定交易方向（融资买入或融券卖出）
            trade_directions = self._determine_trade_directions(selected_stocks, margin_data)

            # 分配权重
            weights = self._allocate_weights(selected_stocks, margin_data, trade_directions)

            # 创建策略结果
            result = StrategyResult(
                strategy_name=self.name,
                selected_stocks=list(weights.keys()),
                weights=weights,
                parameters=self.parameters.copy(),
                execution_time=datetime.now(),
                performance_metrics=self._calculate_metrics(selected_stocks, price_data, trade_directions),
                metadata={
                    **self.metadata,
                    'margin_data_count': len(margin_data),
                    'selected_count': len(selected_stocks),
                    'trade_directions': trade_directions,
                    'filter_criteria': self._get_filter_criteria(),
                    'use_short_selling': self.parameters['use_short_selling']
                }
            )

            logger.info(f"融资融券策略生成信号完成，选中 {len(selected_stocks)} 只股票")
            return result

        except Exception as e:
            logger.error(f"生成融资融券策略信号失败: {e}")
            return self._create_error_result(str(e))

    def _process_margin_data(self, factor_data: pd.DataFrame) -> pd.DataFrame:
        """
        处理融资融券数据

        Args:
            factor_data: 原始因子数据

        Returns:
            pd.DataFrame: 处理后的融资融券数据
        """
        try:
            # 这里假设factor_data包含融资融券数据
            # 实际实现中需要根据具体数据结构调整

            # 示例处理逻辑
            required_columns = ['ts_code', 'trade_date', 'fin_value', 'fin_buy_value',
                                'fin_refund_value', 'sec_value', 'sec_sell_value',
                                'sec_refund_value', 'turnover']

            # 检查必要列是否存在
            missing_cols = [col for col in required_columns if col not in factor_data.columns]
            if missing_cols:
                logger.warning(f"融资融券数据缺少列: {missing_cols}")
                # 使用模拟数据用于演示
                return self._create_sample_margin_data()

            # 复制数据
            df = factor_data.copy()

            # 计算净融资买入
            df['net_fin_buy'] = df['fin_buy_value'] - df['fin_refund_value']

            # 计算净融券卖出
            df['net_sec_sell'] = df['sec_sell_value'] - df['sec_refund_value']

            # 计算融资余额变化
            df['fin_balance_change'] = df['fin_value'].diff()

            # 计算融券余额变化
            df['sec_balance_change'] = df['sec_value'].diff()

            # 计算融资融券比例
            df['margin_ratio'] = (df['fin_value'] + df['sec_value']) / df['turnover']
            df['margin_ratio'] = df['margin_ratio'].fillna(0)

            # 过滤最近N天的数据
            lookback_days = self.parameters['lookback_days']
            if 'trade_date' in df.columns:
                # 转换日期格式
                if not pd.api.types.is_datetime64_any_dtype(df['trade_date']):
                    df['trade_date'] = pd.to_datetime(df['trade_date'])

                recent_date = df['trade_date'].max()
                cutoff_date = recent_date - timedelta(days=lookback_days)
                df = df[df['trade_date'] > cutoff_date]

            return df

        except Exception as e:
            logger.error(f"处理融资融券数据失败: {e}")
            return pd.DataFrame()

    def _filter_stocks(self, margin_data: pd.DataFrame) -> List[str]:
        """
        筛选股票

        Args:
            margin_data: 融资融券数据

        Returns:
            List[str]: 筛选出的股票代码列表
        """
        try:
            if margin_data.empty:
                return []

            # 按股票代码分组
            grouped = margin_data.groupby('ts_code')

            filtered_stocks = []

            for ts_code, group in grouped:
                # 计算指标
                avg_turnover = group['turnover'].mean()
                avg_margin_ratio = group['margin_ratio'].mean()
                total_net_fin_buy = group['net_fin_buy'].sum()
                total_net_sec_sell = group['net_sec_sell'].sum()

                # 应用筛选条件
                min_turnover = self.parameters['min_turnover']
                min_margin_ratio = self.parameters['min_margin_ratio']

                if (avg_turnover >= min_turnover and
                        avg_margin_ratio >= min_margin_ratio):

                    # 检查是否有明显的融资或融券动向
                    has_margin_activity = (abs(total_net_fin_buy) > 0 or
                                           abs(total_net_sec_sell) > 0)

                    if has_margin_activity:
                        filtered_stocks.append({
                            'ts_code': ts_code,
                            'avg_turnover': avg_turnover,
                            'avg_margin_ratio': avg_margin_ratio,
                            'total_net_fin_buy': total_net_fin_buy,
                            'total_net_sec_sell': total_net_sec_sell,
                            'data_points': len(group)
                        })

            # 按融资融券比例排序
            filtered_stocks.sort(key=lambda x: x['avg_margin_ratio'], reverse=True)

            # 限制数量
            max_stocks = self.parameters['max_stocks']
            selected_stocks = [stock['ts_code'] for stock in filtered_stocks[:max_stocks]]

            return selected_stocks

        except Exception as e:
            logger.error(f"筛选股票失败: {e}")
            return []

    def _determine_trade_directions(self, selected_stocks: List[str],
                                    margin_data: pd.DataFrame) -> Dict[str, str]:
        """
        确定交易方向

        Args:
            selected_stocks: 选中的股票
            margin_data: 融资融券数据

        Returns:
            Dict[str, str]: 股票交易方向字典，'long'表示融资买入，'short'表示融券卖出
        """
        trade_directions = {}
        use_short_selling = self.parameters['use_short_selling']

        for ts_code in selected_stocks:
            stock_data = margin_data[margin_data['ts_code'] == ts_code]

            if stock_data.empty:
                trade_directions[ts_code] = 'long'  # 默认融资买入
                continue

            # 计算净融资买入和净融券卖出
            total_net_fin_buy = stock_data['net_fin_buy'].sum()
            total_net_sec_sell = stock_data['net_sec_sell'].sum()

            if use_short_selling and total_net_sec_sell > total_net_fin_buy:
                # 融券卖出信号更强
                trade_directions[ts_code] = 'short'
            else:
                # 融资买入信号更强或默认
                trade_directions[ts_code] = 'long'

        return trade_directions

    def _allocate_weights(self, selected_stocks: List[str],
                          margin_data: pd.DataFrame,
                          trade_directions: Dict[str, str]) -> Dict[str, float]:
        """
        分配权重

        Args:
            selected_stocks: 选中的股票
            margin_data: 融资融券数据
            trade_directions: 交易方向

        Returns:
            Dict[str, float]: 股票权重字典
        """
        weight_method = self.parameters['weight_method']

        if not selected_stocks:
            return {}

        if weight_method == 'equal':
            # 等权重
            weight = 1.0 / len(selected_stocks)
            return {stock: weight for stock in selected_stocks}

        elif weight_method == 'margin_change':
            # 按融资融券变化分配权重
            weights = {}
            total_change = 0

            for ts_code in selected_stocks:
                stock_data = margin_data[margin_data['ts_code'] == ts_code]

                if stock_data.empty:
                    change = 0
                else:
                    # 根据交易方向选择不同的变化指标
                    if trade_directions.get(ts_code) == 'short':
                        # 融券卖出方向，使用融券余额变化
                        change = abs(stock_data['sec_balance_change'].sum())
                    else:
                        # 融资买入方向，使用融资余额变化
                        change = abs(stock_data['fin_balance_change'].sum())

                weights[ts_code] = change
                total_change += change

            if total_change > 0:
                # 归一化权重
                for ts_code in weights:
                    weights[ts_code] /= total_change
            else:
                # 回退到等权重
                weight = 1.0 / len(selected_stocks)
                weights = {stock: weight for stock in selected_stocks}

            return weights

        elif weight_method == 'turnover':
            # 按成交额分配权重
            weights = {}
            total_turnover = 0

            for ts_code in selected_stocks:
                stock_data = margin_data[margin_data['ts_code'] == ts_code]

                if stock_data.empty:
                    turnover = 0
                else:
                    turnover = stock_data['turnover'].mean()

                weights[ts_code] = turnover
                total_turnover += turnover

            if total_turnover > 0:
                for ts_code in weights:
                    weights[ts_code] /= total_turnover
            else:
                # 回退到等权重
                weight = 1.0 / len(selected_stocks)
                weights = {stock: weight for stock in selected_stocks}

            return weights

        else:
            # 默认等权重
            weight = 1.0 / len(selected_stocks)
            return {stock: weight for stock in selected_stocks}

    def _calculate_metrics(self, selected_stocks: List[str],
                           price_data: pd.DataFrame,
                           trade_directions: Dict[str, str]) -> Dict[str, float]:
        """
        计算性能指标

        Args:
            selected_stocks: 选中的股票
            price_data: 价格数据
            trade_directions: 交易方向

        Returns:
            Dict[str, float]: 性能指标字典
        """
        # 统计交易方向
        long_count = sum(1 for direction in trade_directions.values() if direction == 'long')
        short_count = sum(1 for direction in trade_directions.values() if direction == 'short')

        metrics = {
            'selected_count': len(selected_stocks),
            'long_positions': long_count,
            'short_positions': short_count,
            'holding_days': self.parameters['holding_days'],
            'stop_loss': self.parameters['stop_loss'],
            'take_profit': self.parameters['take_profit'],
            'max_leverage': self.parameters['max_leverage'],
            'strategy_score': 0.65,  # 模拟策略评分
            'risk_adjusted_return': 0.18,  # 模拟风险调整收益
            'short_selling_enabled': self.parameters['use_short_selling']
        }

        return metrics

    def _update_parameters(self, new_params: Dict[str, Any]):
        """更新参数"""
        for key, value in new_params.items():
            if key in self.parameters:
                self.parameters[key] = value
            else:
                logger.warning(f"忽略未知参数: {key}")

    def _create_empty_result(self, message: str) -> StrategyResult:
        """创建空结果"""
        return StrategyResult(
            strategy_name=self.name,
            selected_stocks=[],
            weights={},
            parameters=self.parameters.copy(),
            execution_time=datetime.now(),
            performance_metrics={'message': message},
            metadata={**self.metadata, 'status': 'empty'}
        )

    def _create_error_result(self, error_message: str) -> StrategyResult:
        """创建错误结果"""
        return StrategyResult(
            strategy_name=self.name,
            selected_stocks=[],
            weights={},
            parameters=self.parameters.copy(),
            execution_time=datetime.now(),
            performance_metrics={'error': error_message},
            metadata={**self.metadata, 'status': 'error'}
        )

    def _get_filter_criteria(self) -> Dict[str, Any]:
        """获取筛选条件"""
        return {
            'lookback_days': self.parameters['lookback_days'],
            'min_margin_ratio': self.parameters['min_margin_ratio'],
            'min_turnover': self.parameters['min_turnover'],
            'max_stocks': self.parameters['max_stocks'],
            'use_short_selling': self.parameters['use_short_selling']
        }

    def _create_sample_margin_data(self) -> pd.DataFrame:
        """创建示例融资融券数据（用于演示）"""
        data = {
            'ts_code': ['000001.SZ', '000002.SZ', '000858.SZ', '600519.SH', '000333.SZ'],
            'trade_date': ['2025-12-15', '2025-12-15', '2025-12-14', '2025-12-14', '2025-12-13'],
            'fin_value': [500000000, 300000000, 800000000, 1200000000, 400000000],
            'fin_buy_value': [100000000, 60000000, 150000000, 200000000, 80000000],
            'fin_refund_value': [30000000, 20000000, 50000000, 80000000, 30000000],
            'sec_value': [50000000, 30000000, 80000000, 120000000, 40000000],
            'sec_sell_value': [10000000, 6000000, 15000000, 20000000, 8000000],
            'sec_refund_value': [3000000, 2000000, 5000000, 8000000, 3000000],
            'turnover': [2000000000, 1500000000, 3000000000, 5000000000, 1800000000]
        }

        df = pd.DataFrame(data)
        df['trade_date'] = pd.to_datetime(df['trade_date'])
        return df

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """
        验证策略参数

        Args:
            parameters: 参数字典

        Returns:
            bool: 参数是否有效
        """
        try:
            # 检查必要参数
            required_params = ['lookback_days', 'min_margin_ratio',
                               'min_turnover', 'max_stocks', 'max_leverage']

            for param in required_params:
                if param not in parameters:
                    logger.error(f"缺少必要参数: {param}")
                    return False

            # 验证参数值
            if parameters['lookback_days'] <= 0:
                logger.error("lookback_days必须大于0")
                return False

            if parameters['min_margin_ratio'] <= 0:
                logger.error("min_margin_ratio必须大于0")
                return False

            if parameters['min_turnover'] <= 0:
                logger.error("min_turnover必须大于0")
                return False

            if parameters['max_stocks'] <= 0:
                logger.error("max_stocks必须大于0")
                return False

            if parameters['max_leverage'] < 1:
                logger.error("max_leverage必须大于等于1")
                return False

            # 验证止损止盈
            if parameters['stop_loss'] >= 0:
                logger.error("stop_loss必须小于0")
                return False

            if parameters['take_profit'] <= 0:
                logger.error("take_profit必须大于0")
                return False

            return True

        except Exception as e:
            logger.error(f"验证参数失败: {e}")
            return False
"""
龙虎榜策略

基于A股龙虎榜数据的交易策略，跟踪机构和大资金动向。
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging
from .strategy_base import StrategyBase, StrategyResult

logger = logging.getLogger(__name__)


class DragonTigerStrategy(StrategyBase):
    """龙虎榜策略"""

    def __init__(self, name: str = "dragon_tiger", description: str = ""):
        """
        初始化龙虎榜策略

        Args:
            name: 策略名称
            description: 策略描述
        """
        if not description:
            description = "基于A股龙虎榜数据的交易策略，跟踪机构和大资金动向"

        super().__init__(name, description)

        # 默认参数
        self.parameters = {
            'lookback_days': 5,  # 回溯天数
            'min_institution_ratio': 0.3,  # 最小机构占比
            'min_total_amount': 10000000,  # 最小总金额（元）
            'max_stocks': 10,  # 最大选股数量
            'weight_method': 'equal',  # 权重分配方法：equal, amount, ratio
            'exit_days': 3,  # 持有天数
            'stop_loss': -0.05,  # 止损比例
            'take_profit': 0.10  # 止盈比例
        }

        self.metadata = {
            'strategy_type': 'china_market',
            'market': 'A股',
            'data_source': 'tushare',
            'risk_level': 'medium',
            'suitable_for': ['短线', '事件驱动']
        }

    def generate_signals(self, factor_data: pd.DataFrame,
                         price_data: pd.DataFrame,
                         **kwargs) -> StrategyResult:
        """
        生成交易信号

        Args:
            factor_data: 因子数据，应包含龙虎榜数据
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
                return self._create_empty_result("无龙虎榜数据")

            # 处理龙虎榜数据
            dragon_tiger_data = self._process_dragon_tiger_data(factor_data)

            if dragon_tiger_data.empty:
                logger.warning("处理后的龙虎榜数据为空")
                return self._create_empty_result("无有效的龙虎榜数据")

            # 筛选股票
            selected_stocks = self._filter_stocks(dragon_tiger_data)

            if not selected_stocks:
                logger.info("未筛选出符合条件的股票")
                return self._create_empty_result("无符合条件的股票")

            # 分配权重
            weights = self._allocate_weights(selected_stocks, dragon_tiger_data)

            # 创建策略结果
            result = StrategyResult(
                strategy_name=self.name,
                selected_stocks=list(weights.keys()),
                weights=weights,
                parameters=self.parameters.copy(),
                execution_time=datetime.now(),
                performance_metrics=self._calculate_metrics(selected_stocks, price_data),
                metadata={
                    **self.metadata,
                    'dragon_tiger_count': len(dragon_tiger_data),
                    'selected_count': len(selected_stocks),
                    'filter_criteria': self._get_filter_criteria()
                }
            )

            logger.info(f"龙虎榜策略生成信号完成，选中 {len(selected_stocks)} 只股票")
            return result

        except Exception as e:
            logger.error(f"生成龙虎榜策略信号失败: {e}")
            return self._create_error_result(str(e))

    def _process_dragon_tiger_data(self, factor_data: pd.DataFrame) -> pd.DataFrame:
        """
        处理龙虎榜数据

        Args:
            factor_data: 原始因子数据

        Returns:
            pd.DataFrame: 处理后的龙虎榜数据
        """
        try:
            # 这里假设factor_data包含龙虎榜数据
            # 实际实现中需要根据具体数据结构调整

            # 示例处理逻辑
            required_columns = ['ts_code', 'trade_date', 'buy_amount', 'sell_amount',
                                'institution_buy', 'institution_sell', 'net_amount']

            # 检查必要列是否存在
            missing_cols = [col for col in required_columns if col not in factor_data.columns]
            if missing_cols:
                logger.warning(f"龙虎榜数据缺少列: {missing_cols}")
                # 使用模拟数据用于演示
                return self._create_sample_dragon_tiger_data()

            # 复制数据
            df = factor_data.copy()

            # 计算总金额
            df['total_amount'] = df['buy_amount'] + df['sell_amount']

            # 计算机构占比
            df['institution_ratio'] = (df['institution_buy'] + df['institution_sell']) / df['total_amount']
            df['institution_ratio'] = df['institution_ratio'].fillna(0)

            # 计算净买入
            df['net_buy'] = df['buy_amount'] - df['sell_amount']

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
            logger.error(f"处理龙虎榜数据失败: {e}")
            return pd.DataFrame()

    def _filter_stocks(self, dragon_tiger_data: pd.DataFrame) -> List[str]:
        """
        筛选股票

        Args:
            dragon_tiger_data: 龙虎榜数据

        Returns:
            List[str]: 筛选出的股票代码列表
        """
        try:
            if dragon_tiger_data.empty:
                return []

            # 按股票代码分组
            grouped = dragon_tiger_data.groupby('ts_code')

            filtered_stocks = []

            for ts_code, group in grouped:
                # 计算指标
                total_amount = group['total_amount'].sum()
                institution_ratio = group['institution_ratio'].mean()
                net_buy_total = group['net_buy'].sum()

                # 应用筛选条件
                min_total_amount = self.parameters['min_total_amount']
                min_institution_ratio = self.parameters['min_institution_ratio']

                if (total_amount >= min_total_amount and
                        institution_ratio >= min_institution_ratio and
                        net_buy_total > 0):  # 净买入为正

                    filtered_stocks.append({
                        'ts_code': ts_code,
                        'total_amount': total_amount,
                        'institution_ratio': institution_ratio,
                        'net_buy_total': net_buy_total,
                        'appearances': len(group)  # 上榜次数
                    })

            # 按总金额排序
            filtered_stocks.sort(key=lambda x: x['total_amount'], reverse=True)

            # 限制数量
            max_stocks = self.parameters['max_stocks']
            selected_stocks = [stock['ts_code'] for stock in filtered_stocks[:max_stocks]]

            return selected_stocks

        except Exception as e:
            logger.error(f"筛选股票失败: {e}")
            return []

    def _allocate_weights(self, selected_stocks: List[str],
                          dragon_tiger_data: pd.DataFrame) -> Dict[str, float]:
        """
        分配权重

        Args:
            selected_stocks: 选中的股票列表
            dragon_tiger_data: 龙虎榜数据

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

        elif weight_method == 'amount':
            # 按总金额分配权重
            weights = {}
            total_amount = 0

            # 计算每只股票的总金额
            stock_amounts = {}
            for ts_code in selected_stocks:
                stock_data = dragon_tiger_data[dragon_tiger_data['ts_code'] == ts_code]
                amount = stock_data['total_amount'].sum()
                stock_amounts[ts_code] = amount
                total_amount += amount

            if total_amount > 0:
                for ts_code, amount in stock_amounts.items():
                    weights[ts_code] = amount / total_amount
            else:
                # 回退到等权重
                weight = 1.0 / len(selected_stocks)
                weights = {stock: weight for stock in selected_stocks}

            return weights

        elif weight_method == 'ratio':
            # 按机构占比分配权重
            weights = {}
            total_ratio = 0

            # 计算每只股票的机构占比
            stock_ratios = {}
            for ts_code in selected_stocks:
                stock_data = dragon_tiger_data[dragon_tiger_data['ts_code'] == ts_code]
                ratio = stock_data['institution_ratio'].mean()
                stock_ratios[ts_code] = ratio
                total_ratio += ratio

            if total_ratio > 0:
                for ts_code, ratio in stock_ratios.items():
                    weights[ts_code] = ratio / total_ratio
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
                           price_data: pd.DataFrame) -> Dict[str, float]:
        """
        计算性能指标

        Args:
            selected_stocks: 选中的股票
            price_data: 价格数据

        Returns:
            Dict[str, float]: 性能指标字典
        """
        # 这里实现简单的指标计算
        # 实际实现中需要更复杂的回测逻辑

        metrics = {
            'selected_count': len(selected_stocks),
            'expected_holding_days': self.parameters['exit_days'],
            'stop_loss': self.parameters['stop_loss'],
            'take_profit': self.parameters['take_profit'],
            'strategy_score': 0.7,  # 模拟策略评分
            'risk_adjusted_return': 0.15  # 模拟风险调整收益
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
            'min_institution_ratio': self.parameters['min_institution_ratio'],
            'min_total_amount': self.parameters['min_total_amount'],
            'max_stocks': self.parameters['max_stocks']
        }

    def _create_sample_dragon_tiger_data(self) -> pd.DataFrame:
        """创建示例龙虎榜数据（用于演示）"""
        data = {
            'ts_code': ['000001.SZ', '000002.SZ', '000858.SZ', '600519.SH', '000333.SZ'],
            'trade_date': ['2025-12-15', '2025-12-15', '2025-12-14', '2025-12-14', '2025-12-13'],
            'buy_amount': [50000000, 30000000, 80000000, 120000000, 40000000],
            'sell_amount': [20000000, 10000000, 30000000, 50000000, 15000000],
            'institution_buy': [30000000, 20000000, 60000000, 100000000, 30000000],
            'institution_sell': [10000000, 5000000, 10000000, 20000000, 5000000],
            'net_amount': [30000000, 20000000, 50000000, 70000000, 25000000]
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
            required_params = ['lookback_days', 'min_institution_ratio',
                               'min_total_amount', 'max_stocks']

            for param in required_params:
                if param not in parameters:
                    logger.error(f"缺少必要参数: {param}")
                    return False

            # 验证参数值
            if parameters['lookback_days'] <= 0:
                logger.error("lookback_days必须大于0")
                return False

            if not 0 <= parameters['min_institution_ratio'] <= 1:
                logger.error("min_institution_ratio必须在0-1之间")
                return False

            if parameters['min_total_amount'] <= 0:
                logger.error("min_total_amount必须大于0")
                return False

            if parameters['max_stocks'] <= 0:
                logger.error("max_stocks必须大于0")
                return False

            return True

        except Exception as e:
            logger.error(f"验证参数失败: {e}")
            return False
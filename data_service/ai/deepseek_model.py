"""
DeepSeek AI模型集成

集成DeepSeek AI模型，提供中国市场相关的AI分析功能。
使用通用的 OpenAIProvider 来避免重复代码。
"""

import os
import json
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import logging
from dataclasses import asdict

from .llm_integration import OpenAIProvider, LLMResponse, TradingInsight
from ..config.config_loader import get_config

logger = logging.getLogger(__name__)


class DeepSeekModel(OpenAIProvider):
    """DeepSeek AI模型 - 使用通用OpenAIProvider"""

    def __init__(self, api_key: Optional[str] = None, model: str = "deepseek-chat", **kwargs):
        """
        初始化DeepSeek模型

        Args:
            api_key: DeepSeek API密钥，如果为None则从config.json读取
            model: 模型名称
            **kwargs: 其他参数
        """
        # 从配置中读取API密钥
        config = get_config()
        deepseek_config = config.get_deepseek_config()

        api_key = api_key or deepseek_config.api_key
        model = model or deepseek_config.model

        # 调用父类初始化
        super().__init__(
            api_key=api_key,
            model=model,
            base_url="https://api.deepseek.com/v1",
            **kwargs
        )

        logger.info(f"DeepSeek模型初始化成功: {self.model}")

    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        info = super().get_model_info()
        info.update({
            'provider': 'DeepSeek',
            'context_length': 32768,  # DeepSeek上下文长度
            'supports_chinese': True,
            'supports_streaming': True,
            'pricing': {
                'input': 0.00014,  # 每1K tokens输入价格（美元）
                'output': 0.00028   # 每1K tokens输出价格（美元）
            }
        })
        return info

    def generate_trading_insight(self, market_data: Dict[str, Any],
                                 analysis_type: str = "technical",
                                 **kwargs) -> TradingInsight:
        """
        生成交易洞察

        Args:
            market_data: 市场数据
            analysis_type: 分析类型（technical, fundamental, sentiment等）
            **kwargs: 其他参数

        Returns:
            TradingInsight: 交易洞察
        """
        try:
            # 构建提示词
            prompt = self._build_trading_insight_prompt(market_data, analysis_type, **kwargs)

            # 生成响应
            response = self.generate_response(prompt, **kwargs)

            # 解析响应为交易洞察
            insight = self._parse_trading_insight(response.content, market_data, analysis_type)

            return insight

        except Exception as e:
            logger.error(f"生成交易洞察失败: {e}")
            return self._create_error_insight(str(e))

    def analyze_china_market(self, stock_data: Dict[str, Any],
                             analysis_focus: str = "comprehensive",
                             **kwargs) -> Dict[str, Any]:
        """
        分析中国市场

        Args:
            stock_data: 股票数据
            analysis_focus: 分析重点（comprehensive, technical, fundamental, sentiment）
            **kwargs: 其他参数

        Returns:
            Dict[str, Any]: 分析结果
        """
        try:
            # 构建中国市场分析提示词
            prompt = self._build_china_market_prompt(stock_data, analysis_focus, **kwargs)

            # 生成响应
            response = self.generate_response(prompt, **kwargs)

            # 解析响应
            analysis_result = self._parse_china_market_analysis(response.content, stock_data)

            return {
                'analysis': analysis_result,
                'raw_response': response.content,
                'model': self.model,
                'timestamp': datetime.now().isoformat(),
                'analysis_focus': analysis_focus
            }

        except Exception as e:
            logger.error(f"分析中国市场失败: {e}")
            return {
                'error': str(e),
                'model': self.model,
                'timestamp': datetime.now().isoformat()
            }

    def is_available(self) -> bool:
        """检查模型是否可用"""
        return bool(self.api_key)

    def _build_trading_insight_prompt(self, market_data: Dict[str, Any],
                                      analysis_type: str, **kwargs) -> str:
        """构建交易洞察提示词"""
        symbol = market_data.get('symbol', '未知股票')
        data_type = market_data.get('data_type', 'daily')

        prompt_templates = {
            'technical': f"""作为专业的量化交易AI，请分析以下A股技术数据并提供交易洞察：

股票代码：{symbol}
数据类型：{data_type}

数据摘要：
{json.dumps(market_data.get('summary', {}), ensure_ascii=False, indent=2)}

请提供：
1. 技术分析（趋势、支撑阻力、指标信号）
2. 交易建议（买入/卖出/持有）
3. 风险提示
4. 关键价格位
5. 置信度评估

请用中文回答，专注于A股市场特性。""",

            'fundamental': f"""作为专业的财务分析AI，请分析以下A股基本面数据：

股票代码：{symbol}

基本面数据：
{json.dumps(market_data.get('fundamental', {}), ensure_ascii=False, indent=2)}

请提供：
1. 财务健康度分析
2. 估值评估
3. 行业地位分析
4. 投资建议
5. 风险因素

请用中文回答，考虑中国会计准则和A股市场特点。""",

            'sentiment': f"""作为市场情绪分析AI，请分析以下A股情绪数据：

股票代码：{symbol}

情绪数据：
{json.dumps(market_data.get('sentiment', {}), ensure_ascii=False, indent=2)}

请提供：
1. 市场情绪分析
2. 资金流向解读
3. 新闻舆情影响
4. 情绪驱动的交易机会
5. 情绪风险提示

请用中文回答，考虑中国投资者行为特点。"""
        }

        return prompt_templates.get(analysis_type, prompt_templates['technical'])

    def _build_china_market_prompt(self, stock_data: Dict[str, Any],
                                   analysis_focus: str, **kwargs) -> str:
        """构建中国市场分析提示词"""
        symbol = stock_data.get('symbol', '未知股票')

        focus_descriptions = {
            'comprehensive': '全面分析（技术+基本面+情绪）',
            'technical': '技术分析',
            'fundamental': '基本面分析',
            'sentiment': '市场情绪分析',
            'risk': '风险评估',
            'opportunity': '机会识别'
        }

        focus_desc = focus_descriptions.get(analysis_focus, '全面分析')

        prompt = f"""作为专注于中国A股市场的专业AI分析师，请对以下股票进行{focus_desc}：

股票代码：{symbol}
分析重点：{analysis_focus}

相关数据：
{json.dumps(stock_data, ensure_ascii=False, indent=2)}

请提供详细的分析报告，包括：
1. 当前市场环境下的定位
2. 关键指标分析
3. 与中国市场相关的特殊因素（政策、行业周期、资金流向等）
4. 具体的交易建议
5. 风险控制和仓位建议
6. 时间框架建议

请用专业的中文回答，考虑T+1、涨跌幅限制等A股特有规则。"""

        return prompt

    def _parse_trading_insight(self, response_content: str,
                               market_data: Dict[str, Any],
                               analysis_type: str) -> TradingInsight:
        """解析交易洞察"""
        symbol = market_data.get('symbol', '未知股票')

        return TradingInsight(
            insight_type=analysis_type,
            content=response_content,
            confidence=0.75,
            symbols=[symbol],
            timeframe='短期',
            reasoning='基于DeepSeek AI分析生成',
            timestamp=datetime.now()
        )

    def _parse_china_market_analysis(self, response_content: str,
                                     stock_data: Dict[str, Any]) -> Dict[str, Any]:
        """解析中国市场分析"""
        return {
            'analysis_content': response_content,
            'summary': 'DeepSeek AI生成的中国市场分析',
            'key_points': ['AI生成的分析报告'],
            'recommendations': ['请结合其他分析工具使用'],
            'risk_factors': ['AI分析仅供参考，投资需谨慎']
        }

    def _create_error_insight(self, error_message: str) -> TradingInsight:
        """创建错误洞察"""
        return TradingInsight(
            insight_type='error',
            content=f"生成交易洞察失败：{error_message}",
            confidence=0.0,
            symbols=[],
            timeframe='N/A',
            reasoning='API调用失败',
            timestamp=datetime.now()
        )


# 工厂函数
def create_deepseek_model(api_key: Optional[str] = None, **kwargs) -> DeepSeekModel:
    """
    创建DeepSeek模型实例

    Args:
        api_key: API密钥
        **kwargs: 其他参数

    Returns:
        DeepSeekModel: 模型实例
    """
    return DeepSeekModel(api_key=api_key, **kwargs)

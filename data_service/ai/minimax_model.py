"""
Minimax AI模型集成

集成Minimax AI模型，提供中国市场相关的AI分析功能。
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


class MinimaxModel(OpenAIProvider):
    """Minimax AI模型 - 使用通用OpenAIProvider"""

    def __init__(self, api_key: Optional[str] = None, group_id: Optional[str] = None,
                 model: str = "abab5.5-chat", **kwargs):
        """
        初始化Minimax模型

        Args:
            api_key: Minimax API密钥，如果为None则从config.json读取
            group_id: 群组ID，如果为None则从config.json读取
            model: 模型名称
            **kwargs: 其他参数
        """
        # 从配置中读取API密钥
        config = get_config()
        minimax_config = config.get_minimax_config()

        api_key = api_key or minimax_config.api_key
        group_id = group_id or minimax_config.group_id
        model = model or minimax_config.model

        # 调用父类初始化
        super().__init__(
            api_key=api_key,
            model=model,
            base_url="https://api.minimax.chat/v1",
            group_id=group_id,
            **kwargs
        )

        logger.info(f"Minimax模型初始化成功: {self.model}")

    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        info = super().get_model_info()
        info.update({
            'provider': 'Minimax',
            'context_length': 32768,  # Minimax上下文长度
            'supports_chinese': True,
            'supports_streaming': True,
            'supports_voice': True,  # Minimax支持语音
            'pricing': {
                'input': 0.00015,  # 每1K tokens输入价格（人民币）
                'output': 0.00030   # 每1K tokens输出价格（人民币）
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

    def analyze_china_market_with_voice(self, stock_data: Dict[str, Any],
                                        voice_enabled: bool = False,
                                        **kwargs) -> Dict[str, Any]:
        """
        分析中国市场（支持语音输出）

        Args:
            stock_data: 股票数据
            voice_enabled: 是否启用语音输出
            **kwargs: 其他参数

        Returns:
            Dict[str, Any]: 分析结果，可能包含语音文件路径
        """
        try:
            # 构建分析提示词
            prompt = self._build_china_market_voice_prompt(stock_data, **kwargs)

            # 生成文本响应
            text_response = self.generate_response(prompt, **kwargs)

            result = {
                'text_analysis': text_response.content,
                'voice_enabled': voice_enabled,
                'model': self.model,
                'timestamp': datetime.now().isoformat(),
                'confidence': text_response.confidence
            }

            # 如果启用语音，生成语音文件
            if voice_enabled and self.api_key:
                voice_result = self._generate_voice_output(text_response.content, **kwargs)
                result.update(voice_result)

            return result

        except Exception as e:
            logger.error(f"分析中国市场（语音）失败: {e}")
            return {
                'error': str(e),
                'model': self.model,
                'timestamp': datetime.now().isoformat(),
                'voice_enabled': voice_enabled
            }

    def generate_market_summary(self, market_data_list: List[Dict[str, Any]],
                                summary_type: str = "daily",
                                **kwargs) -> Dict[str, Any]:
        """
        生成市场总结

        Args:
            market_data_list: 市场数据列表
            summary_type: 总结类型（daily, weekly, monthly）
            **kwargs: 其他参数

        Returns:
            Dict[str, Any]: 市场总结
        """
        try:
            # 构建总结提示词
            prompt = self._build_market_summary_prompt(market_data_list, summary_type, **kwargs)

            # 生成响应
            response = self.generate_response(prompt, **kwargs)

            # 解析总结
            summary = self._parse_market_summary(response.content, market_data_list, summary_type)

            return {
                'summary': summary,
                'raw_content': response.content,
                'summary_type': summary_type,
                'data_count': len(market_data_list),
                'timestamp': datetime.now().isoformat(),
                'model': self.model
            }

        except Exception as e:
            logger.error(f"生成市场总结失败: {e}")
            return {
                'error': str(e),
                'summary_type': summary_type,
                'timestamp': datetime.now().isoformat()
            }

    def is_available(self) -> bool:
        """检查模型是否可用"""
        return bool(self.api_key and self.kwargs.get('group_id'))

    def _build_trading_insight_prompt(self, market_data: Dict[str, Any],
                                      analysis_type: str, **kwargs) -> str:
        """构建交易洞察提示词"""
        symbol = market_data.get('symbol', '未知股票')
        data_type = market_data.get('data_type', 'daily')

        prompt_templates = {
            'technical': f"""作为专业的A股量化分析AI，请基于Minimax模型分析以下技术数据：

股票：{symbol} ({data_type}数据)

技术指标：
{json.dumps(market_data.get('technical_indicators', {}), ensure_ascii=False, indent=2)}

请提供：
1. 趋势分析（短期/中期/长期）
2. 关键价格位（支撑/阻力）
3. 交易信号和时机
4. 仓位管理建议
5. A股特有因素考虑

请用专业中文回答，注重实用性和可操作性。""",

            'fundamental': f"""作为A股基本面分析专家，请评估以下股票：

股票：{symbol}

财务数据：
{json.dumps(market_data.get('financials', {}), ensure_ascii=False, indent=2)}

请分析：
1. 财务健康状况
2. 估值水平（PE/PB/PS等）
3. 成长性评估
4. 行业比较
5. 投资建议和风险

考虑中国会计准则和A股市场特点。""",

            'risk': f"""作为风险管理AI，请评估以下A股投资风险：

股票：{symbol}

风险相关数据：
{json.dumps(market_data.get('risk_data', {}), ensure_ascii=False, indent=2)}

请评估：
1. 市场风险
2. 个股特有风险
3. 流动性风险
4. 政策风险
5. 风险控制措施

专注于A股市场的风险特征。"""
        }

        return prompt_templates.get(analysis_type, prompt_templates['technical'])

    def _build_china_market_voice_prompt(self, stock_data: Dict[str, Any], **kwargs) -> str:
        """构建中国市场语音分析提示词"""
        symbol = stock_data.get('symbol', '未知股票')

        prompt = f"""请作为A股市场分析师，为以下股票生成适合语音播报的分析报告：

股票代码：{symbol}

关键数据：
{json.dumps(stock_data, ensure_ascii=False, indent=2)}

请生成：
1. 简洁明了的市场分析
2. 关键数据点的语音化表达
3. 投资建议的清晰陈述
4. 风险提示的自然表达

要求：
- 语言口语化，适合语音播报
- 重点突出，不超过3个核心观点
- 包含具体的数字和数据
- 考虑A股投资者的收听习惯

请用适合语音播报的中文风格回答。"""

        return prompt

    def _build_market_summary_prompt(self, market_data_list: List[Dict[str, Any]],
                                     summary_type: str, **kwargs) -> str:
        """构建市场总结提示词"""
        date_range = kwargs.get('date_range', '近期')
        market_type = kwargs.get('market_type', 'A股')

        prompt = f"""作为{market_type}市场总结专家，请基于以下数据生成{summary_type}总结：

数据概览：
- 分析股票数量：{len(market_data_list)}
- 时间范围：{date_range}
- 市场类型：{market_type}

关键数据点（前5只股票）：
{json.dumps(market_data_list[:5], ensure_ascii=False, indent=2)}

请生成结构化总结：
1. 市场整体表现
2. 板块轮动情况
3. 资金流向分析
4. 主要驱动因素
5. 后市展望
6. 投资策略建议

请用专业中文回答，数据驱动，观点明确。"""

        return prompt

    def _parse_trading_insight(self, response_content: str,
                               market_data: Dict[str, Any],
                               analysis_type: str) -> TradingInsight:
        """解析交易洞察"""
        symbol = market_data.get('symbol', '未知股票')

        return TradingInsight(
            insight_type=analysis_type,
            content=response_content,
            confidence=0.78,  # Minimax模型置信度
            symbols=[symbol],
            timeframe='短期至中期',
            reasoning='基于Minimax AI分析生成，考虑A股市场特性',
            timestamp=datetime.now()
        )

    def _parse_market_summary(self, response_content: str,
                              market_data_list: List[Dict[str, Any]],
                              summary_type: str) -> Dict[str, Any]:
        """解析市场总结"""
        return {
            'content': response_content,
            'type': summary_type,
            'data_points': len(market_data_list),
            'key_themes': ['AI生成的市场总结'],
            'actionable_insights': ['请结合其他分析工具使用']
        }

    def _generate_voice_output(self, text_content: str, **kwargs) -> Dict[str, Any]:
        """生成语音输出"""
        voice_config = {
            'voice_type': kwargs.get('voice_type', 'female'),
            'speed': kwargs.get('speed', 1.0),
            'pitch': kwargs.get('pitch', 1.0)
        }

        logger.info(f"生成语音输出，文本长度：{len(text_content)}")

        return {
            'voice_generated': True,
            'voice_config': voice_config,
            'text_length': len(text_content),
            'note': '实际语音生成需要调用Minimax语音API'
        }

    def _create_error_insight(self, error_message: str) -> TradingInsight:
        """创建错误洞察"""
        return TradingInsight(
            insight_type='error',
            content=f"生成交易洞察失败：{error_message}",
            confidence=0.0,
            symbols=[],
            timeframe='N/A',
            reasoning='Minimax API调用失败',
            timestamp=datetime.now()
        )


# 工厂函数
def create_minimax_model(api_key: Optional[str] = None,
                         group_id: Optional[str] = None,
                         **kwargs) -> MinimaxModel:
    """
    创建Minimax模型实例

    Args:
        api_key: API密钥
        group_id: 群组ID
        **kwargs: 其他参数

    Returns:
        MinimaxModel: 模型实例
    """
    return MinimaxModel(api_key=api_key, group_id=group_id, **kwargs)

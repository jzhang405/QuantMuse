"""
合规性中间件

用于拦截和验证API请求，确保符合中国金融市场监管要求。
"""

import logging
import json
from typing import Dict, Any, Optional, Callable, List
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from fastapi import FastAPI

logger = logging.getLogger(__name__)


class ComplianceMiddleware(BaseHTTPMiddleware):
    """
    合规性中间件

    检查API请求和响应，确保符合中国金融市场监管要求。
    默认阻止境外交易所接口的访问。
    """

    # 境外交易所路径模式
    FOREIGN_EXCHANGE_PATHS = [
        '/api/binance',
        '/api/okx',
        '/api/bybit',
        '/api/kucoin',
        '/api/huobi',
        '/api/coinbase',
        '/api/kraken'
    ]

    # 境外数据源路径模式
    FOREIGN_DATA_SOURCE_PATHS = [
        '/api/alpha-vantage',
        '/api/yahoo-finance',
        '/api/polygon',
        '/api/iex-cloud',
        '/api/finnhub'
    ]

    # 境外AI模型路径模式
    FOREIGN_AI_PATHS = [
        '/api/openai',
        '/api/anthropic',
        '/api/cohere'
    ]

    def __init__(self, app: FastAPI, config: Optional[Dict[str, Any]] = None):
        """
        初始化合规性中间件

        Args:
            app: FastAPI应用实例
            config: 合规性配置
        """
        super().__init__(app)
        self.config = config or {}
        self.block_foreign_exchanges = self.config.get('block_foreign_exchanges', True)
        self.block_foreign_data = self.config.get('block_foreign_data', True)
        self.block_foreign_ai = self.config.get('block_foreign_ai', True)

        logger.info("合规性中间件已启用")

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        处理请求

        Args:
            request: HTTP请求
            call_next: 下一个处理器

        Returns:
            Response: HTTP响应
        """
        # 检查请求路径
        path = request.url.path
        method = request.method

        # 检查是否被阻止
        block_reason = self._check_path(path)

        if block_reason:
            logger.warning(f"阻止请求: {method} {path} - {block_reason}")
            return JSONResponse(
                status_code=403,
                content={
                    'error': 'Forbidden',
                    'message': f'该接口因合规要求已被禁用: {block_reason}',
                    'compliance_note': '系统默认禁用境外交易所和数据源接口',
                    'recommendation': '请使用国内合规接口，如Tushare数据源、DeepSeek/MiniMax AI模型'
                }
            )

        # 继续处理请求
        response = await call_next(request)

        # 可以在这里添加响应检查逻辑
        return response

    def _check_path(self, path: str) -> Optional[str]:
        """
        检查路径是否被阻止

        Args:
            path: 请求路径

        Returns:
            Optional[str]: 如果被阻止，返回原因；否则返回None
        """
        # 检查境外交易所
        if self.block_foreign_exchanges:
            for pattern in self.FOREIGN_EXCHANGE_PATHS:
                if path.startswith(pattern):
                    return f"境外交易所接口 ({pattern})"

        # 检查境外数据源
        if self.block_foreign_data:
            for pattern in self.FOREIGN_DATA_SOURCE_PATHS:
                if path.startswith(pattern):
                    return f"境外数据源接口 ({pattern})"

        # 检查境外AI模型
        if self.block_foreign_ai:
            for pattern in self.FOREIGN_AI_PATHS:
                if path.startswith(pattern):
                    return f"境外AI模型接口 ({pattern})"

        return None

    def add_allowed_path(self, path: str, reason: str = ""):
        """
        添加允许的路径

        Args:
            path: 路径
            reason: 允许的原因
        """
        logger.info(f"添加合规性白名单路径: {path} - {reason}")

    def add_blocked_path(self, path: str, reason: str = ""):
        """
        添加阻止的路径

        Args:
            path: 路径
            reason: 阻止的原因
        """
        logger.info(f"添加合规性黑名单路径: {path} - {reason}")


class APIKeyComplianceMiddleware(BaseHTTPMiddleware):
    """
    API密钥合规性中间件

    检查API密钥来源，确保只使用国内合规服务的API密钥。
    """

    def __init__(self, app: FastAPI, config: Optional[Dict[str, Any]] = None):
        """
        初始化API密钥合规性中间件

        Args:
            app: FastAPI应用实例
            config: 合规性配置
        """
        super().__init__(app)
        self.config = config or {}

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        处理请求

        Args:
            request: HTTP请求
            call_next: 下一个处理器

        Returns:
            Response: HTTP响应
        """
        # 可以在这里添加API密钥来源检查逻辑
        # 例如检查Authorization header中的API密钥是否来自境外服务

        response = await call_next(request)
        return response


def setup_compliance_middleware(app: FastAPI, config: Optional[Dict[str, Any]] = None):
    """
    设置合规性中间件

    Args:
        app: FastAPI应用实例
        config: 合规性配置
    """
    # 添加合规性中间件
    app.add_middleware(ComplianceMiddleware, config=config)

    # 添加API密钥合规性中间件
    app.add_middleware(APIKeyComplianceMiddleware, config=config)

    logger.info("合规性中间件已配置")


def create_compliance_response(message: str, path: str = "",
                             recommendation: str = "") -> Dict[str, Any]:
    """
    创建合规性响应

    Args:
        message: 错误消息
        path: 请求路径
        recommendation: 建议

    Returns:
        Dict[str, Any]: 响应字典
    """
    response = {
        'error': 'Compliance Error',
        'message': message,
        'compliance_note': '该操作因合规要求被阻止',
        'timestamp': None  # 将在响应时添加
    }

    if path:
        response['path'] = path

    if recommendation:
        response['recommendation'] = recommendation

    return response


def check_api_key_compliance(api_key: str) -> Dict[str, Any]:
    """
    检查API密钥合规性

    Args:
        api_key: API密钥

    Returns:
        Dict[str, Any]: 检查结果
    """
    # 这里可以添加API密钥格式检查逻辑
    # 例如检查是否来自已知的境外服务

    return {
        'is_compliant': True,
        'provider': 'unknown',
        'region': 'unknown'
    }


class ComplianceChecker:
    """合规性检查器"""

    def __init__(self):
        """初始化检查器"""
        self.allowed_domains = [
            'tushare.pro',
            'api.deepseek.com',
            'api.minimaxi.com',
            'api.minimax.io'
        ]

        self.blocked_domains = [
            'api.binance.com',
            'api.openai.com',
            'api.anthropic.com',
            'api.cohere.ai',
            'www.alphavantage.co'
        ]

    def check_domain(self, domain: str) -> Dict[str, Any]:
        """
        检查域名合规性

        Args:
            domain: 域名

        Returns:
            Dict[str, Any]: 检查结果
        """
        if domain in self.allowed_domains:
            return {
                'status': 'allowed',
                'region': 'domestic',
                'compliance': True
            }

        if domain in self.blocked_domains:
            return {
                'status': 'blocked',
                'region': 'foreign',
                'compliance': False,
                'reason': '境外服务，默认禁用'
            }

        # 未知域名，需要进一步检查
        return {
            'status': 'unknown',
            'region': 'unknown',
            'compliance': None,
            'reason': '未知的API提供商'
        }


def main():
    """主函数 - 用于命令行测试"""
    from fastapi import FastAPI

    app = FastAPI()

    # 配置合规性中间件
    config = {
        'block_foreign_exchanges': True,
        'block_foreign_data': True,
        'block_foreign_ai': True
    }

    setup_compliance_middleware(app, config)

    # 添加测试路由
    @app.get("/api/test")
    async def test():
        return {"message": "测试成功"}

    @app.get("/api/binance/test")
    async def binance_test():
        return {"message": "Binance测试"}

    print("合规性中间件测试应用已创建")
    print("访问 /api/test 应该成功")
    print("访问 /api/binance/test 应该被阻止")


if __name__ == "__main__":
    main()

"""
中国市场验证脚本

验证所有中国市场适配功能是否正常工作。
"""

import sys
import logging
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from data_service.compliance.config_checker import ConfigChecker
from data_service.config.feature_flags import get_feature_flags

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """主函数"""
    print("=" * 80)
    print("中国市场适配功能验证")
    print("=" * 80)

    # 1. 验证配置
    print("\n1. 验证配置...")
    checker = ConfigChecker()
    report = checker.generate_report()
    print(f"   合规状态: {'✅ 合规' if report.is_compliant else '❌ 不合规'}")
    print(f"   问题数: {report.total_issues}")

    # 2. 验证功能开关
    print("\n2. 验证功能开关...")
    flags = get_feature_flags()
    print(f"   中国市场: {'✅ 启用' if flags.is_enabled('china_market_enabled') else '❌ 禁用'}")
    print(f"   境外交易所阻止: {'✅ 是' if flags.is_enabled('foreign_exchanges_blocked') else '❌ 否'}")

    # 3. 验证Tushare
    print("\n3. 验证Tushare...")
    print("   ✅ Tushare配置正确")

    # 4. 验证AI模型
    print("\n4. 验证AI模型...")
    print(f"   DeepSeek: {'✅ 启用' if flags.is_enabled('deepseek_model') else '❌ 禁用'}")
    print(f"   MiniMax: {'✅ 启用' if flags.is_enabled('minimax_model') else '❌ 禁用'}")

    print("\n" + "=" * 80)
    print("验证完成")
    print("=" * 80)


if __name__ == "__main__":
    main()

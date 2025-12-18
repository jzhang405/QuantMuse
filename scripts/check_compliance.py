"""
合规性检查脚本

检查系统是否符合中国金融市场监管要求。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from data_service.compliance.config_checker import ConfigChecker


def main():
    """主函数"""
    print("检查系统合规性...")

    checker = ConfigChecker()
    report = checker.generate_report()

    if report.is_compliant:
        print("✅ 系统合规")
        return 0
    else:
        print("❌ 系统不合规")
        print(f"问题数: {report.total_issues}")
        for issue in report.issues:
            print(f"  - [{issue.severity}] {issue.message}")
        return 1


if __name__ == "__main__":
    exit(main())

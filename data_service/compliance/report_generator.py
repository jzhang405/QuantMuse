"""
合规性报告生成器

生成详细的中国市场适配合规性报告，包括合规状态、问题分析和改进建议。
"""

import json
import csv
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime
from dataclasses import asdict

from .config_checker import ComplianceReport, ComplianceIssue

logger = logging.getLogger(__name__)


class ReportGenerator:
    """合规性报告生成器"""

    def __init__(self, output_dir: str = "reports"):
        """
        初始化报告生成器

        Args:
            output_dir: 报告输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_json_report(self, report: ComplianceReport,
                           filename: str = None) -> str:
        """
        生成JSON格式报告

        Args:
            report: 合规性报告
            filename: 文件名（不含扩展名）

        Returns:
            str: 报告文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"compliance_report_{timestamp}"

        report_path = self.output_dir / f"{filename}.json"

        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report.to_dict(), f, ensure_ascii=False, indent=2)

        logger.info(f"JSON报告已生成: {report_path}")
        return str(report_path)

    def generate_html_report(self, report: ComplianceReport,
                           filename: str = None) -> str:
        """
        生成HTML格式报告

        Args:
            report: 合规性报告
            filename: 文件名（不含扩展名）

        Returns:
            str: 报告文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"compliance_report_{timestamp}"

        report_path = self.output_dir / f"{filename}.html"

        html_content = self._build_html_content(report)

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        logger.info(f"HTML报告已生成: {report_path}")
        return str(report_path)

    def generate_markdown_report(self, report: ComplianceReport,
                               filename: str = None) -> str:
        """
        生成Markdown格式报告

        Args:
            report: 合规性报告
            filename: 文件名（不含扩展名）

        Returns:
            str: 报告文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"compliance_report_{timestamp}"

        report_path = self.output_dir / f"{filename}.md"

        md_content = self._build_markdown_content(report)

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(md_content)

        logger.info(f"Markdown报告已生成: {report_path}")
        return str(report_path)

    def generate_csv_report(self, report: ComplianceReport,
                          filename: str = None) -> str:
        """
        生成CSV格式报告（问题列表）

        Args:
            report: 合规性报告
            filename: 文件名（不含扩展名）

        Returns:
            str: 报告文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"compliance_issues_{timestamp}"

        report_path = self.output_dir / f"{filename}.csv"

        with open(report_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)

            # 写入标题行
            writer.writerow([
                '序号', '严重级别', '类别', '消息', '文件路径',
                '配置键', '建议', '时间戳'
            ])

            # 写入问题列表
            for i, issue in enumerate(report.issues, 1):
                writer.writerow([
                    i,
                    issue.severity,
                    issue.category,
                    issue.message,
                    issue.file_path or '',
                    issue.config_key or '',
                    issue.recommendation or '',
                    report.timestamp
                ])

        logger.info(f"CSV报告已生成: {report_path}")
        return str(report_path)

    def generate_summary_report(self, report: ComplianceReport,
                              filename: str = None) -> str:
        """
        生成摘要报告

        Args:
            report: 合规性报告
            filename: 文件名（不含扩展名）

        Returns:
            str: 报告文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"compliance_summary_{timestamp}"

        report_path = self.output_dir / f"{filename}.txt"

        summary = self._build_summary_text(report)

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(summary)

        logger.info(f"摘要报告已生成: {report_path}")
        return str(report_path)

    def generate_all_formats(self, report: ComplianceReport,
                           base_filename: str = None) -> Dict[str, str]:
        """
        生成所有格式的报告

        Args:
            report: 合规性报告
            base_filename: 基础文件名（不含扩展名）

        Returns:
            Dict[str, str]: 格式到文件路径的映射
        """
        if not base_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"compliance_report_{timestamp}"

        results = {}

        try:
            results['json'] = self.generate_json_report(report, base_filename)
        except Exception as e:
            logger.error(f"生成JSON报告失败: {e}")

        try:
            results['html'] = self.generate_html_report(report, base_filename)
        except Exception as e:
            logger.error(f"生成HTML报告失败: {e}")

        try:
            results['markdown'] = self.generate_markdown_report(report, base_filename)
        except Exception as e:
            logger.error(f"生成Markdown报告失败: {e}")

        try:
            results['csv'] = self.generate_csv_report(report, base_filename)
        except Exception as e:
            logger.error(f"生成CSV报告失败: {e}")

        try:
            results['summary'] = self.generate_summary_report(report, base_filename)
        except Exception as e:
            logger.error(f"生成摘要报告失败: {e}")

        return results

    def _build_html_content(self, report: ComplianceReport) -> str:
        """构建HTML内容"""
        status_class = "compliant" if report.is_compliant else "non-compliant"
        status_text = "合规" if report.is_compliant else "不合规"

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>合规性检查报告</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
            line-height: 1.6;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            color: #333;
        }}
        .header {{
            text-align: center;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 10px;
            margin-bottom: 30px;
        }}
        .status {{
            display: inline-block;
            padding: 10px 20px;
            border-radius: 25px;
            font-weight: bold;
            margin: 10px 0;
        }}
        .compliant {{
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }}
        .non-compliant {{
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .summary-card {{
            padding: 20px;
            background: white;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border-left: 4px solid #667eea;
        }}
        .summary-card h3 {{
            margin: 0 0 10px 0;
            color: #667eea;
        }}
        .summary-card .number {{
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }}
        .issues {{
            margin-top: 30px;
        }}
        .issue {{
            margin-bottom: 20px;
            padding: 20px;
            background: white;
            border-radius: 10px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }}
        .issue-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }}
        .severity {{
            padding: 5px 10px;
            border-radius: 15px;
            font-size: 0.9em;
            font-weight: bold;
        }}
        .severity-ERROR {{
            background-color: #f8d7da;
            color: #721c24;
        }}
        .severity-WARNING {{
            background-color: #fff3cd;
            color: #856404;
        }}
        .severity-INFO {{
            background-color: #d1ecf1;
            color: #0c5460;
        }}
        .category {{
            font-weight: bold;
            color: #667eea;
        }}
        .recommendation {{
            margin-top: 10px;
            padding: 10px;
            background-color: #f8f9fa;
            border-left: 3px solid #667eea;
            border-radius: 5px;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: #666;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>合规性检查报告</h1>
        <div class="status {status_class}">
            {status_text}
        </div>
        <p>检查时间: {report.timestamp}</p>
    </div>

    <div class="summary">
        <div class="summary-card">
            <h3>总问题数</h3>
            <div class="number">{report.total_issues}</div>
        </div>
        <div class="summary-card">
            <h3>错误</h3>
            <div class="number" style="color: #721c24;">{report.errors}</div>
        </div>
        <div class="summary-card">
            <h3>警告</h3>
            <div class="number" style="color: #856404;">{report.warnings}</div>
        </div>
        <div class="summary-card">
            <h3>信息</h3>
            <div class="number" style="color: #0c5460;">{report.infos}</div>
        </div>
    </div>

    <div class="issues">
        <h2>问题详情</h2>
"""

        if report.issues:
            for i, issue in enumerate(report.issues, 1):
                html += f"""
        <div class="issue">
            <div class="issue-header">
                <div>
                    <span class="category">{issue.category}</span>
                    <span style="margin-left: 10px; color: #666;">#{i}</span>
                </div>
                <span class="severity severity-{issue.severity}">{issue.severity}</span>
            </div>
            <div class="message">
                <strong>消息:</strong> {issue.message}
            </div>
"""
                if issue.config_key:
                    html += f"""
            <div class="config-key">
                <strong>配置键:</strong> {issue.config_key}
            </div>
"""
                if issue.recommendation:
                    html += f"""
            <div class="recommendation">
                <strong>建议:</strong> {issue.recommendation}
            </div>
"""
                html += "        </div>\n"
        else:
            html += """
        <div class="issue">
            <p>✅ 未发现合规性问题</p>
        </div>
"""

        html += """
    </div>

    <div class="footer">
        <p>Generated by QuantMuse Compliance Checker</p>
    </div>
</body>
</html>
"""

        return html

    def _build_markdown_content(self, report: ComplianceReport) -> str:
        """构建Markdown内容"""
        status_text = "✅ 合规" if report.is_compliant else "❌ 不合规"

        md = f"""# 合规性检查报告

## 概要

- **合规状态**: {status_text}
- **检查时间**: {report.timestamp}
- **总问题数**: {report.total_issues}

## 统计

| 严重级别 | 数量 |
|---------|------|
| 错误 | {report.errors} |
| 警告 | {report.warnings} |
| 信息 | {report.infos} |

## 问题详情

"""

        if report.issues:
            for i, issue in enumerate(report.issues, 1):
                md += f"""### {i}. [{issue.severity}] {issue.category}

**消息**: {issue.message}

"""
                if issue.config_key:
                    md += f"**配置键**: `{issue.config_key}`\n\n"
                if issue.recommendation:
                    md += f"**建议**: {issue.recommendation}\n\n"
                md += "---\n\n"
        else:
            md += "✅ 未发现合规性问题\n\n"

        md += """
## 附录

### 合规性类别说明

- **FOREIGN_EXCHANGE**: 境外交易所接口
- **DATA_SOURCE**: 境外数据源
- **AI_MODEL**: 境外AI模型
- **STORAGE**: 数据存储位置

### 严重级别说明

- **ERROR**: 必须修复的严重问题
- **WARNING**: 建议修复的警告
- **INFO**: 提供参考的信息

---

*Generated by QuantMuse Compliance Checker*
"""

        return md

    def _build_summary_text(self, report: ComplianceReport) -> str:
        """构建摘要文本"""
        status_text = "合规" if report.is_compliant else "不合规"

        summary = f"""
{'=' * 80}
                    合规性检查摘要报告
{'=' * 80}

检查时间: {report.timestamp}
合规状态: {status_text}

统计信息:
  总问题数: {report.total_issues}
  错误数:   {report.errors}
  警告数:   {report.warnings}
  信息数:   {report.infos}

{'=' * 80}
"""

        if report.issues:
            summary += "\n问题列表:\n"
            summary += "-" * 80 + "\n\n"

            for i, issue in enumerate(report.issues, 1):
                summary += f"{i}. [{issue.severity}] {issue.category}\n"
                summary += f"   消息: {issue.message}\n"
                if issue.config_key:
                    summary += f"   配置键: {issue.config_key}\n"
                if issue.recommendation:
                    summary += f"   建议: {issue.recommendation}\n"
                summary += "\n"
        else:
            summary += "\n✅ 未发现合规性问题\n"

        summary += "\n" + "=" * 80 + "\n"
        summary += "Generated by QuantMuse Compliance Checker\n"
        summary += "=" * 80 + "\n"

        return summary


def main():
    """主函数 - 用于命令行测试"""
    from .config_checker import ConfigChecker

    checker = ConfigChecker()
    report = checker.generate_report()

    generator = ReportGenerator()
    files = generator.generate_all_formats(report)

    print("\n所有格式报告已生成:")
    for format_type, file_path in files.items():
        print(f"  {format_type.upper()}: {file_path}")


if __name__ == "__main__":
    main()

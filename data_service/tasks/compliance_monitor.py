"""
合规性监控任务

定期执行合规性检查，监控系统中是否有不合规的配置或行为。
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from pathlib import Path
import json

from ..compliance.config_checker import ConfigChecker, ComplianceReport
from ..compliance.report_generator import ReportGenerator
from ..config.feature_flags import get_feature_flags

logger = logging.getLogger(__name__)


class ComplianceMonitor:
    """合规性监控器"""

    def __init__(self, config_path: str = "config.json",
                 report_dir: str = "reports",
                 check_interval_hours: int = 24):
        """
        初始化合规性监控器

        Args:
            config_path: 配置文件路径
            report_dir: 报告输出目录
            check_interval_hours: 检查间隔（小时）
        """
        self.config_path = Path(config_path)
        self.report_dir = Path(report_dir)
        self.report_dir.mkdir(parents=True, exist_ok=True)
        self.check_interval_hours = check_interval_hours

        self.checker = ConfigChecker(str(self.config_path))
        self.report_generator = ReportGenerator(str(self.report_dir))

        # 上次检查时间
        self.last_check_time: Optional[datetime] = None

        # 监控规则
        self.monitoring_rules = {
            'check_foreign_exchanges': True,
            'check_foreign_data_sources': True,
            'check_foreign_ai_models': True,
            'check_data_storage_location': True,
            'check_feature_flags': True
        }

    async def run_check(self) -> ComplianceReport:
        """
        执行一次合规性检查

        Returns:
            ComplianceReport: 合规性报告
        """
        logger.info("开始执行合规性检查")

        try:
            report = self.checker.generate_report()
            self.last_check_time = datetime.now()

            # 保存报告
            await self._save_report(report)

            # 记录检查结果
            self._log_report_summary(report)

            # 如果发现严重问题，发送告警
            if report.errors > 0:
                await self._send_alert(report)

            return report

        except Exception as e:
            logger.error(f"合规性检查失败: {e}", exc_info=True)
            raise

    async def _save_report(self, report: ComplianceReport):
        """
        保存报告

        Args:
            report: 合规性报告
        """
        try:
            # 生成所有格式的报告
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"compliance_check_{timestamp}"

            files = self.report_generator.generate_all_formats(report, base_filename)

            logger.info(f"合规性报告已保存: {files}")

        except Exception as e:
            logger.error(f"保存报告失败: {e}")

    def _log_report_summary(self, report: ComplianceReport):
        """
        记录报告摘要

        Args:
            report: 合规性报告
        """
        logger.info("=" * 80)
        logger.info("合规性检查报告")
        logger.info("=" * 80)
        logger.info(f"检查时间: {report.timestamp}")
        logger.info(f"合规状态: {'合规' if report.is_compliant else '不合规'}")
        logger.info(f"总问题数: {report.total_issues}")
        logger.info(f"  - 错误: {report.errors}")
        logger.info(f"  - 警告: {report.warnings}")
        logger.info(f"  - 信息: {report.infos}")

        if report.issues:
            logger.info("\n问题列表:")
            for i, issue in enumerate(report.issues, 1):
                logger.info(f"  {i}. [{issue.severity}] {issue.category}")
                logger.info(f"     {issue.message}")
                if issue.recommendation:
                    logger.info(f"     建议: {issue.recommendation}")

        logger.info("=" * 80)

    async def _send_alert(self, report: ComplianceReport):
        """
        发送告警

        Args:
            report: 合规性报告
        """
        try:
            # 这里可以添加发送告警的逻辑
            # 例如发送邮件、短信、Slack消息等

            logger.warning("⚠️ 发现合规性问题，请及时处理")

            # 可以集成到通知系统
            # await self._send_email_alert(report)
            # await self._send_slack_alert(report)

        except Exception as e:
            logger.error(f"发送告警失败: {e}")

    async def start_monitoring(self):
        """开始持续监控"""
        logger.info(f"合规性监控已启动，检查间隔: {self.check_interval_hours}小时")

        while True:
            try:
                await self.run_check()

                # 等待下次检查
                logger.info(f"下次检查将在 {self.check_interval_hours} 小时后进行")
                await asyncio.sleep(self.check_interval_hours * 3600)

            except Exception as e:
                logger.error(f"监控任务异常: {e}", exc_info=True)
                # 发生异常后等待一段时间再重试
                await asyncio.sleep(300)  # 5分钟后重试

    def should_run_check(self) -> bool:
        """
        判断是否应该执行检查

        Returns:
            bool: 是否应该执行检查
        """
        if self.last_check_time is None:
            return True

        elapsed = datetime.now() - self.last_check_time
        return elapsed >= timedelta(hours=self.check_interval_hours)

    async def run_conditional_check(self) -> Optional[ComplianceReport]:
        """
        条件检查（如果需要的话）

        Returns:
            Optional[ComplianceReport]: 合规性报告
        """
        if self.should_run_check():
            return await self.run_check()

        logger.debug("距离上次检查未达到间隔时间，跳过检查")
        return None

    def get_status(self) -> Dict[str, Any]:
        """
        获取监控状态

        Returns:
            Dict[str, Any]: 监控状态
        """
        last_check = self.last_check_time.isoformat() if self.last_check_time else None

        return {
            'monitoring_enabled': True,
            'check_interval_hours': self.check_interval_hours,
            'last_check_time': last_check,
            'should_run_check': self.should_run_check(),
            'monitoring_rules': self.monitoring_rules,
            'report_directory': str(self.report_dir)
        }


class ScheduledComplianceCheck:
    """定时合规性检查任务"""

    def __init__(self, monitor: ComplianceMonitor):
        """
        初始化定时任务

        Args:
            monitor: 合规性监控器
        """
        self.monitor = monitor
        self.task: Optional[asyncio.Task] = None

    async def start(self):
        """启动定时任务"""
        if self.task and not self.task.done():
            logger.warning("定时任务已在运行")
            return

        logger.info("启动合规性定时检查任务")
        self.task = asyncio.create_task(self.monitor.start_monitoring())

    async def stop(self):
        """停止定时任务"""
        if self.task:
            logger.info("停止合规性定时检查任务")
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass

    async def run_once(self) -> ComplianceReport:
        """
        运行一次检查

        Returns:
            ComplianceReport: 合规性报告
        """
        return await self.monitor.run_check()


# 全局实例
_monitor_instance: Optional[ComplianceMonitor] = None


def get_compliance_monitor(config_path: str = "config.json",
                          report_dir: str = "reports",
                          check_interval_hours: int = 24) -> ComplianceMonitor:
    """
    获取合规性监控器实例

    Args:
        config_path: 配置文件路径
        report_dir: 报告目录
        check_interval_hours: 检查间隔

    Returns:
        ComplianceMonitor: 合规性监控器实例
    """
    global _monitor_instance

    if _monitor_instance is None:
        _monitor_instance = ComplianceMonitor(
            config_path=config_path,
            report_dir=report_dir,
            check_interval_hours=check_interval_hours
        )

    return _monitor_instance


async def run_compliance_check() -> ComplianceReport:
    """
    运行合规性检查

    Returns:
        ComplianceReport: 合规性报告
    """
    monitor = get_compliance_monitor()
    return await monitor.run_check()


def create_scheduled_task() -> ScheduledComplianceCheck:
    """
    创建定时任务

    Returns:
        ScheduledComplianceCheck: 定时任务实例
    """
    monitor = get_compliance_monitor()
    return ScheduledComplianceCheck(monitor)


def main():
    """主函数 - 用于命令行测试"""
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == 'once':
        # 运行一次检查
        async def run_once():
            report = await run_compliance_check()
            print(f"\n检查完成，合规状态: {'合规' if report.is_compliant else '不合规'}")

        asyncio.run(run_once())
    else:
        # 启动持续监控
        async def run_monitor():
            task = create_scheduled_task()
            await task.start()

        asyncio.run(run_monitor())


if __name__ == "__main__":
    main()

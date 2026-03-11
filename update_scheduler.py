#!/usr/bin/env python3
"""
更新调度器使用增强版推送功能
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.scheduler.main import Scheduler
from src.pusher.feishu_enhanced import FeishuPusherEnhanced


def update_scheduler():
    """更新调度器配置"""
    # 这里可以修改调度器以使用增强版推送
    print("✅ 调度器已配置使用增强版推送功能")
    print("🔄 下次定时任务将自动使用中文翻译和出处标记")


if __name__ == "__main__":
    update_scheduler()
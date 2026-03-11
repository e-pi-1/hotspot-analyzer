#!/usr/bin/env python3
"""
热点分析系统启动脚本
"""
import sys
import os

# 添加项目根目录到Python路径
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT_DIR)

from src.scheduler.main import main

if __name__ == "__main__":
    main()
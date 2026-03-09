"""
通用工具函数
"""
from loguru import logger
from datetime import datetime
from typing import Optional
import sys

sys.path.append(".")
from config.settings import settings


def setup_logging(
    log_file: str = None,
    level: str = None,
    rotation: str = "1 day",
    retention: str = "7 days"
):
    """
    配置日志
    
    Args:
        log_file: 日志文件路径
        level: 日志级别
        rotation: 轮转策略
        retention: 保留策略
    """
    log_file = log_file or settings.LOG_FILE
    level = level or settings.LOG_LEVEL
    
    # 移除默认处理器
    logger.remove()
    
    # 添加控制台输出
    logger.add(
        sys.stderr,
        level=level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        colorize=True,
    )
    
    # 添加文件输出
    logger.add(
        log_file,
        level=level,
        rotation=rotation,
        retention=retention,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    )
    
    logger.info("日志系统初始化完成")


def load_config():
    """加载配置"""
    return settings


def parse_time(time_str: str) -> Optional[datetime]:
    """
    解析时间字符串
    
    支持格式:
    - 2024-01-01 12:00:00
    - 2024-01-01T12:00:00
    - 2024/01/01 12:00
    """
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y/%m/%d %H:%M",
        "%Y-%m-%d",
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(time_str, fmt)
        except ValueError:
            continue
    
    return None


def format_number(num: int) -> str:
    """格式化数字（万/亿）"""
    if num >= 100000000:
        return f"{num / 100000000:.1f}亿"
    elif num >= 10000:
        return f"{num / 10000:.1f}万"
    else:
        return str(num)

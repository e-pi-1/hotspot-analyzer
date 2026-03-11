"""
系统配置模块
"""
from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """系统配置"""
    
    # 项目配置
    PROJECT_NAME: str = "Hotspot Analyzer"
    DEBUG: bool = True
    
    # 飞书配置
    FEISHU_APP_ID: str = ""
    FEISHU_APP_SECRET: str = ""
    FEISHU_CHAT_ID: str = ""
    
    # MongoDB 配置
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "hotspot_analyzer"
    
    # Redis 配置
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # 采集配置
    COLLECT_INTERVAL_MINUTES: int = 15
    MAX_ARTICLES_PER_RUN: int = 100
    USER_AGENT: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    
    # 热点领域配置 - 根据提供的数据源调整
    HOTSPOT_FIELDS: List[str] = ["ai", "economy", "military", "chinese_media"]
    
    # 热度计算权重
    WEIGHT_READ: float = 0.3
    WEIGHT_COMMENT: float = 0.4
    WEIGHT_SHARE: float = 0.3
    TIME_DECAY_FACTOR: float = 0.95  # 每小时衰减系数
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "data/hotspot.log"
    
    # API 配置
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 全局配置实例
settings = Settings()


def get_settings() -> Settings:
    """获取配置实例"""
    return settings
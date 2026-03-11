"""
数据采集模块
"""
from .base import BaseCollector
from .military import MilitaryCollector
from .finance import FinanceCollector
from .ai_tech import AITechCollector
from .general import GeneralCollector

__all__ = [
    "BaseCollector",
    "MilitaryCollector",
    "FinanceCollector",
    "AITechCollector",
    "GeneralCollector",
]
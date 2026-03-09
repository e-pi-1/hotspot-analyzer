"""
热点分析引擎
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta
from loguru import logger
import sys
import os

# 添加项目根目录到路径
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT_DIR)

from config.settings import settings


class ArticleData:
    """文章数据模型（简化版，避免循环导入）"""
    def __init__(self, title, url, source, field, publish_time=None, content="",
                 read_count=0, comment_count=0, share_count=0, extra=None):
        self.title = title
        self.url = url
        self.source = source
        self.field = field
        self.publish_time = publish_time or datetime.now()
        self.content = content
        self.read_count = read_count
        self.comment_count = comment_count
        self.share_count = share_count
        self.extra = extra or {}
        self.collected_at = datetime.now()
    
    def to_dict(self):
        return {
            "title": self.title, "url": self.url, "source": self.source,
            "field": self.field, "publish_time": self.publish_time,
            "content": self.content, "read_count": self.read_count,
            "comment_count": self.comment_count, "share_count": self.share_count,
            "extra": self.extra, "collected_at": self.collected_at,
        }


class HotspotAnalyzer:
    """热点分析引擎"""
    
    def __init__(self):
        self.weights = {
            "read": settings.WEIGHT_READ,
            "comment": settings.WEIGHT_COMMENT,
            "share": settings.WEIGHT_SHARE,
        }
        self.time_decay = settings.TIME_DECAY_FACTOR
    
    def calculate_hotspot_score(self, article, base_time: datetime = None) -> float:
        """计算热点分数"""
        base_time = base_time or datetime.now()
        
        interaction_score = (
            article.read_count * self.weights["read"] +
            article.comment_count * self.weights["comment"] +
            article.share_count * self.weights["share"]
        )
        
        hours_diff = (base_time - article.collected_at).total_seconds() / 3600
        time_decay = self.time_decay ** hours_diff
        
        source_weight = self._get_source_weight(article.source)
        hotspot_score = interaction_score * time_decay * source_weight
        
        return round(hotspot_score, 2)
    
    def _get_source_weight(self, source: str) -> float:
        """获取来源权重"""
        authority_sources = {
            "国防部": 1.5, "央行官网": 1.5, "新浪财经": 1.2,
            "东方财富": 1.2, "arXiv": 1.3,
        }
        return authority_sources.get(source, 1.0)
    
    def rank_by_field(self, articles: List, field: str, top_n: int = 10) -> List[Dict[str, Any]]:
        """按领域排行"""
        field_articles = [a for a in articles if a.field == field]
        
        ranked = []
        for article in field_articles:
            score = self.calculate_hotspot_score(article)
            ranked.append({"article": article, "hotspot_score": score})
        
        ranked.sort(key=lambda x: x["hotspot_score"], reverse=True)
        return ranked[:top_n]
    
    def get_all_fields_ranking(self, articles: List, top_n: int = 10) -> Dict[str, List[Dict[str, Any]]]:
        """获取所有领域的排行"""
        result = {}
        for field in settings.HOTSPOT_FIELDS:
            result[field] = self.rank_by_field(articles, field, top_n)
        return result
    
    def analyze_trend(self, historical_data: List[Dict], field: str, days: int = 7) -> Dict[str, Any]:
        """分析趋势"""
        return {"field": field, "days": days, "trend": "stable", "avg_hotspot": 0, "peak_time": None}

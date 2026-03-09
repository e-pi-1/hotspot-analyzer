"""
热点分析引擎
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta
from loguru import logger
import sys

sys.path.append(".")
from config.settings import settings
from collectors.base import ArticleData


class HotspotAnalyzer:
    """热点分析引擎"""
    
    def __init__(self):
        self.weights = {
            "read": settings.WEIGHT_READ,
            "comment": settings.WEIGHT_COMMENT,
            "share": settings.WEIGHT_SHARE,
        }
        self.time_decay = settings.TIME_DECAY_FACTOR
    
    def calculate_hotspot_score(
        self,
        article: ArticleData,
        base_time: datetime = None
    ) -> float:
        """
        计算热点分数
        
        公式：热度 = (阅读×0.3 + 评论×0.4 + 分享×0.3) × 时间衰减 × 来源权重
        """
        base_time = base_time or datetime.now()
        
        # 基础互动分数
        interaction_score = (
            article.read_count * self.weights["read"] +
            article.comment_count * self.weights["comment"] +
            article.share_count * self.weights["share"]
        )
        
        # 时间衰减（距离采集时间越久，衰减越多）
        hours_diff = (base_time - article.collected_at).total_seconds() / 3600
        time_decay = self.time_decay ** hours_diff
        
        # 来源权重（可根据来源权威性配置）
        source_weight = self._get_source_weight(article.source)
        
        # 最终热度
        hotspot_score = interaction_score * time_decay * source_weight
        
        return round(hotspot_score, 2)
    
    def _get_source_weight(self, source: str) -> float:
        """获取来源权重"""
        # 权威来源权重更高
        authority_sources = {
            "国防部": 1.5,
            "央行官网": 1.5,
            "新浪财经": 1.2,
            "东方财富": 1.2,
            "arXiv": 1.3,
        }
        return authority_sources.get(source, 1.0)
    
    def rank_by_field(
        self,
        articles: List[ArticleData],
        field: str,
        top_n: int = 10
    ) -> List[Dict[str, Any]]:
        """
        按领域排行
        
        Returns:
            包含文章和热度分数的字典列表
        """
        # 过滤指定领域
        field_articles = [a for a in articles if a.field == field]
        
        # 计算热度分数
        ranked = []
        for article in field_articles:
            score = self.calculate_hotspot_score(article)
            ranked.append({
                "article": article,
                "hotspot_score": score,
            })
        
        # 按热度排序
        ranked.sort(key=lambda x: x["hotspot_score"], reverse=True)
        
        return ranked[:top_n]
    
    def get_all_fields_ranking(
        self,
        articles: List[ArticleData],
        top_n: int = 10
    ) -> Dict[str, List[Dict[str, Any]]]:
        """获取所有领域的排行"""
        result = {}
        for field in settings.HOTSPOT_FIELDS:
            result[field] = self.rank_by_field(articles, field, top_n)
        return result
    
    def analyze_trend(
        self,
        historical_data: List[Dict],
        field: str,
        days: int = 7
    ) -> Dict[str, Any]:
        """
        分析趋势
        
        Args:
            historical_data: 历史数据列表
            field: 领域
            days: 分析天数
            
        Returns:
            趋势分析结果
        """
        # TODO: 实现趋势分析
        return {
            "field": field,
            "days": days,
            "trend": "stable",  # rising/falling/stable
            "avg_hotspot": 0,
            "peak_time": None,
        }

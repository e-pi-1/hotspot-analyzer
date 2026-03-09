"""
MongoDB 数据存储
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from loguru import logger
import sys
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT_DIR)

from config.settings import settings


class MongoDBStorage:
    """MongoDB 存储"""
    
    def __init__(self):
        self.uri = settings.MONGODB_URI
        self.db_name = settings.MONGODB_DB_NAME
        self.client: Optional[MongoClient] = None
        self.db = None
    
    def connect(self):
        """连接数据库"""
        try:
            self.client = MongoClient(self.uri, serverSelectionTimeoutMS=5000)
            self.db = self.client[self.db_name]
            self.client.admin.command('ping')
            logger.info(f"MongoDB 连接成功：{self.uri}")
            self._create_indexes()
        except ConnectionFailure as e:
            logger.error(f"MongoDB 连接失败：{e}")
            raise
    
    def _create_indexes(self):
        """创建索引"""
        self.db.articles.create_index([("url", 1)], unique=True)
        self.db.articles.create_index([("field", 1)])
        self.db.articles.create_index([("publish_time", -1)])
        self.db.articles.create_index([("collected_at", -1)])
        self.db.hotspot_ranking.create_index([("field", 1)])
        self.db.hotspot_ranking.create_index([("date", -1)])
    
    def save_article(self, article: Any) -> bool:
        """保存文章"""
        try:
            data = article.to_dict() if hasattr(article, 'to_dict') else article
            result = self.db.articles.update_one({"url": data.get("url")}, {"$set": data}, upsert=True)
            return result.acknowledged
        except Exception as e:
            logger.error(f"保存文章失败：{e}")
            return False
    
    def save_articles_batch(self, articles: List) -> int:
        """批量保存文章"""
        count = 0
        for article in articles:
            if self.save_article(article):
                count += 1
        return count
    
    def get_recent_articles(self, field: Optional[str] = None, limit: int = 100, hours: int = 24) -> List[Dict]:
        """获取最近的文章"""
        try:
            query = {"collected_at": {"$gte": datetime.now() - timedelta(hours=hours)}}
            if field:
                query["field"] = field
            cursor = self.db.articles.find(query).sort("collected_at", -1).limit(limit)
            return list(cursor)
        except Exception as e:
            logger.error(f"查询文章失败：{e}")
            return []
    
    def save_hotspot_ranking(self, field: str, ranking: List[Dict], date: datetime = None):
        """保存热点排行"""
        try:
            data = {"field": field, "date": date or datetime.now(), "ranking": ranking, "created_at": datetime.now()}
            self.db.hotspot_ranking.insert_one(data)
            logger.info(f"保存 {field} 热点排行，共 {len(ranking)} 条")
        except Exception as e:
            logger.error(f"保存热点排行失败：{e}")
    
    def close(self):
        """关闭连接"""
        if self.client:
            self.client.close()
            logger.info("MongoDB 连接已关闭")

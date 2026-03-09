"""
Redis 缓存
"""
from typing import List, Dict, Any, Optional
import redis
import json
from datetime import datetime, timedelta
from loguru import logger
import sys

sys.path.append(".")
from config.settings import settings


class RedisCache:
    """Redis 缓存"""
    
    def __init__(self):
        self.redis_url = settings.REDIS_URL
        self.client: Optional[redis.Redis] = None
    
    def connect(self):
        """连接 Redis"""
        try:
            self.client = redis.from_url(
                self.redis_url,
                decode_responses=True
            )
            self.client.ping()
            logger.info(f"Redis 连接成功：{self.redis_url}")
        except Exception as e:
            logger.error(f"Redis 连接失败：{e}")
            raise
    
    def set_hotspot_score(self, field: str, url: str, score: float, expire_hours: int = 24):
        """设置热点分数（使用 Sorted Set）"""
        try:
            key = f"hotspot:{field}"
            self.client.zadd(key, {url: score})
            self.client.expire(key, timedelta(hours=expire_hours))
        except Exception as e:
            logger.error(f"设置热点分数失败：{e}")
    
    def get_hotspot_ranking(
        self,
        field: str,
        start: int = 0,
        end: int = 9,
        with_scores: bool = True
    ) -> List:
        """获取热点排行（分数从高到低）"""
        try:
            key = f"hotspot:{field}"
            if with_scores:
                return self.client.zrevrange(key, start, end, withscores=True)
            else:
                return self.client.zrevrange(key, start, end)
        except Exception as e:
            logger.error(f"获取热点排行失败：{e}")
            return []
    
    def set_article_cache(self, url: str, data: Dict, expire_hours: int = 12):
        """缓存文章数据"""
        try:
            key = f"article:{url}"
            self.client.setex(
                key,
                timedelta(hours=expire_hours),
                json.dumps(data, default=str)
            )
        except Exception as e:
            logger.error(f"缓存文章失败：{e}")
    
    def get_article_cache(self, url: str) -> Optional[Dict]:
        """获取缓存的文章"""
        try:
            key = f"article:{url}"
            data = self.client.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            logger.error(f"获取缓存文章失败：{e}")
            return None
    
    def incr_collect_count(self, field: str):
        """增加采集次数计数"""
        try:
            key = f"stats:collect:{field}:{datetime.now().strftime('%Y-%m-%d')}"
            self.client.incr(key)
            self.client.expire(key, timedelta(days=7))
        except Exception as e:
            logger.error(f"增加计数失败：{e}")
    
    def get_stats(self, field: str, date: str = None) -> Dict:
        """获取统计数据"""
        try:
            date = date or datetime.now().strftime('%Y-%m-%d')
            key = f"stats:collect:{field}:{date}"
            count = self.client.get(key)
            return {
                "field": field,
                "date": date,
                "count": int(count) if count else 0,
            }
        except Exception as e:
            logger.error(f"获取统计失败：{e}")
            return {"field": field, "date": date, "count": 0}
    
    def close(self):
        """关闭连接"""
        if self.client:
            self.client.close()
            logger.info("Redis 连接已关闭")

"""
采集器基类
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
import aiohttp
from loguru import logger
import sys

sys.path.append(".")
from config.settings import settings


class ArticleData:
    """文章数据模型"""
    
    def __init__(
        self,
        title: str,
        url: str,
        source: str,
        field: str,
        publish_time: Optional[datetime] = None,
        content: str = "",
        read_count: int = 0,
        comment_count: int = 0,
        share_count: int = 0,
        extra: Optional[Dict] = None
    ):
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
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "title": self.title,
            "url": self.url,
            "source": self.source,
            "field": self.field,
            "publish_time": self.publish_time.isoformat() if self.publish_time else None,
            "content": self.content,
            "read_count": self.read_count,
            "comment_count": self.comment_count,
            "share_count": self.share_count,
            "extra": self.extra,
            "collected_at": self.collected_at.isoformat(),
        }
    
    def __repr__(self):
        return f"<ArticleData title={self.title}, field={self.field}>"


class BaseCollector(ABC):
    """采集器基类"""
    
    def __init__(self, name: str, field: str):
        self.name = name
        self.field = field
        self.session: Optional[aiohttp.ClientSession] = None
        self.headers = {
            "User-Agent": settings.USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(headers=self.headers)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    @abstractmethod
    async def collect(self, limit: int = 50) -> List[ArticleData]:
        """
        采集数据
        
        Args:
            limit: 最大采集数量
            
        Returns:
            文章数据列表
        """
        pass
    
    async def fetch_url(self, url: str, timeout: int = 10) -> Optional[str]:
        """获取网页内容"""
        try:
            async with self.session.get(url, timeout=timeout) as response:
                if response.status == 200:
                    return await response.text()
                else:
                    logger.warning(f"Failed to fetch {url}: {response.status}")
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
        return None
    
    async def fetch_json(self, url: str, timeout: int = 10) -> Optional[Dict]:
        """获取 JSON 数据"""
        try:
            async with self.session.get(url, timeout=timeout) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.warning(f"Failed to fetch JSON {url}: {response.status}")
        except Exception as e:
            logger.error(f"Error fetching JSON {url}: {e}")
        return None
    
    def log_info(self, message: str):
        """记录日志"""
        logger.info(f"[{self.name}] {message}")
    
    def log_error(self, message: str):
        """记录错误日志"""
        logger.error(f"[{self.name}] {message}")

"""
AI 技术领域数据采集器
"""
from typing import List
from datetime import datetime
from .base import BaseCollector, ArticleData
import feedparser


class AITechCollector(BaseCollector):
    """AI 技术领域采集器"""
    
    def __init__(self):
        super().__init__(name="AITechCollector", field="ai")
        
        # 数据源配置
        self.sources = [
            {
                "name": "arXiv CS.AI",
                "url": "http://export.arxiv.org/rss/cs.AI",
                "type": "rss",
            },
            {
                "name": "HuggingFace Blog",
                "url": "https://huggingface.co/blog/feed.xml",
                "type": "rss",
            },
        ]
    
    async def collect(self, limit: int = 50) -> List[ArticleData]:
        """采集 AI 技术新闻"""
        self.log_info(f"开始采集 AI 技术新闻，目标数量：{limit}")
        articles = []
        
        async with self:
            for source in self.sources:
                try:
                    items = await self._collect_rss(source)
                    articles.extend(items)
                    self.log_info(f"{source['name']} 采集到 {len(items)} 篇")
                except Exception as e:
                    self.log_error(f"采集 {source['name']} 失败：{e}")
                
                if len(articles) >= limit:
                    break
        
        self.log_info(f"采集完成，共获取 {len(articles)} 篇文章")
        return articles[:limit]
    
    async def _collect_rss(self, source: dict) -> List[ArticleData]:
        """采集 RSS 源"""
        articles = []
        try:
            import requests
            response = requests.get(source["url"], headers=self.headers, timeout=10)
            if response.status_code != 200:
                return []
            
            feed = feedparser.parse(response.content)
            
            for entry in feed.entries[:25]:
                article = ArticleData(
                    title=entry.get("title", ""),
                    url=entry.get("link", ""),
                    source=source["name"],
                    field=self.field,
                    publish_time=self._parse_time(entry.get("published")),
                    content=entry.get("summary", ""),
                )
                articles.append(article)
        except Exception as e:
            self.log_error(f"RSS 采集失败：{e}")
        
        return articles
    
    def _parse_time(self, time_str) -> datetime:
        """解析时间字符串"""
        if not time_str:
            return datetime.now()
        
        formats = [
            "%a, %d %b %Y %H:%M:%S %Z",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S%z",
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(time_str, fmt)
            except ValueError:
                continue
        
        return datetime.now()

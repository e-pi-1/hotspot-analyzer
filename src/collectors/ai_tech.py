"""
AI 技术领域数据采集器
"""
from typing import List
from datetime import datetime
from .base import BaseCollector, ArticleData
import feedparser
import requests
from bs4 import BeautifulSoup
from loguru import logger


class AITechCollector(BaseCollector):
    """AI 技术领域采集器"""
    
    def __init__(self):
        super().__init__(name="AITechCollector", field="ai")
        
        # 数据源配置 - 根据用户提供的RSS源
        self.sources = [
            {
                "name": "MIT News - Artificial Intelligence",
                "url": "https://news.mit.edu/topic/mitartificial-intelligence2-rss.xml",
                "type": "rss",
            },
            {
                "name": "Microsoft Official Blog",
                "url": "https://blogs.microsoft.com/?feed=rss2",
                "type": "rss",
            },
            # HTML源需要特殊处理
            {
                "name": "OpenAI News",
                "url": "https://openai.com/news/",
                "type": "html",
            },
            {
                "name": "Google DeepMind Blog",
                "url": "https://deepmind.google/blog/",
                "type": "html",
            },
            {
                "name": "Google Research Blog", 
                "url": "https://research.google/blog/",
                "type": "html",
            },
            {
                "name": "AWS Machine Learning Blog",
                "url": "https://aws.amazon.com/blogs/machine-learning/",
                "type": "html",
            },
        ]
    
    async def collect(self, limit: int = 50) -> List[ArticleData]:
        """采集 AI 技术新闻"""
        self.log_info(f"开始采集 AI 技术新闻，目标数量：{limit}")
        articles = []
        
        async with self:
            for source in self.sources:
                try:
                    if source["type"] == "rss":
                        items = await self._collect_rss(source)
                    else:
                        items = await self._collect_html(source)
                    articles.extend(items)
                    self.log_info(f"{source['name']} 采集到 {len(items)} 篇")
                    
                    if len(articles) >= limit:
                        break
                except Exception as e:
                    self.log_error(f"采集 {source['name']} 失败：{e}")
        
        self.log_info(f"采集完成，共获取 {len(articles)} 篇文章")
        return articles[:limit]
    
    async def _collect_rss(self, source: dict) -> List[ArticleData]:
        """采集 RSS 源"""
        articles = []
        try:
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
    
    async def _collect_html(self, source: dict) -> List[ArticleData]:
        """采集 HTML 页面（简化版，实际部署时需要更复杂的解析）"""
        # 对于HTML源，这里先返回模拟数据
        # 实际应用中需要针对每个网站编写特定的解析逻辑
        return self._generate_mock_articles_from_source(source["name"], 3)
    
    def _parse_time(self, time_str) -> datetime:
        """解析时间字符串"""
        if not time_str:
            return datetime.now()
        
        formats = [
            "%a, %d %b %Y %H:%M:%S %Z",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%d",
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(time_str, fmt)
            except ValueError:
                continue
        
        return datetime.now()
    
    def _generate_mock_articles_from_source(self, source: str, count: int) -> List[ArticleData]:
        """从指定源生成模拟文章（用于HTML源的临时方案）"""
        mock_titles = [
            f"{source} 发布重要AI研究成果",
            f"{source} 宣布新的机器学习模型",
            f"{source} 推出创新性AI应用",
            f"{source} 分享AI技术最新进展",
            f"{source} 发表深度学习相关论文",
        ]
        
        articles = []
        for i in range(min(count, len(mock_titles))):
            article = ArticleData(
                title=mock_titles[i],
                url=f"https://example.com/{source.lower().replace(' ', '-')}/{i}",
                source=source,
                field=self.field,
                read_count=1000 * (i + 1),
                comment_count=100 * (i + 1),
                share_count=50 * (i + 1),
            )
            articles.append(article)
        
        return articles
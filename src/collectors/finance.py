"""
金融/经济领域数据采集器
"""
from typing import List
from datetime import datetime
from .base import BaseCollector, ArticleData
from loguru import logger
import feedparser
import requests
from bs4 import BeautifulSoup


class FinanceCollector(BaseCollector):
    """金融/经济领域采集器"""
    
    def __init__(self):
        super().__init__(name="FinanceCollector", field="economy")
        
        # 数据源配置 - 根据用户提供的RSS源
        self.sources = [
            # RSS源（优先使用）
            {
                "name": "Federal Reserve - All Press Releases",
                "url": "https://www.federalreserve.gov/feeds/press_all.xml",
                "type": "rss",
            },
            {
                "name": "Federal Reserve - Monetary Policy", 
                "url": "https://www.federalreserve.gov/feeds/press_monetary.xml",
                "type": "rss",
            },
            {
                "name": "ECB - Press Releases",
                "url": "https://www.ecb.europa.eu/rss/press.html",
                "type": "rss",
            },
            {
                "name": "Microsoft Official Blog",
                "url": "https://blogs.microsoft.com/?feed=rss2",
                "type": "rss",
            },
            # HTML源（需要解析）
            {
                "name": "IMF News",
                "url": "https://www.imf.org/en/news",
                "type": "html",
            },
            {
                "name": "World Bank News",
                "url": "https://www.worldbank.org/ext/en/news", 
                "type": "html",
            },
            {
                "name": "Reuters Business",
                "url": "https://www.reuters.com/business/",
                "type": "html",
            },
        ]
    
    async def collect(self, limit: int = 50) -> List[ArticleData]:
        """采集金融/经济新闻"""
        self.log_info(f"开始采集金融/经济新闻，目标数量：{limit}")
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
        """采集 HTML 页面（简化版，实际需要更复杂的解析）"""
        # 对于HTML源，这里先返回模拟数据
        # 实际部署时需要针对每个网站实现具体的解析逻辑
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
        """为HTML源生成模拟文章（临时方案）"""
        mock_titles = [
            f"{source}最新经济政策分析",
            f"{source}金融市场动态报告", 
            f"{source}全球经济趋势展望",
            f"{source}货币政策解读",
            f"{source}金融监管新规发布"
        ]
        
        articles = []
        for i in range(min(count, len(mock_titles))):
            article = ArticleData(
                title=mock_titles[i],
                url=f"https://example.com/economy/{source.lower().replace(' ', '-')}/{i}",
                source=source,
                field=self.field,
                read_count=1000 * (i + 1),
                comment_count=100 * (i + 1),
                share_count=50 * (i + 1),
            )
            articles.append(article)
        
        return articles
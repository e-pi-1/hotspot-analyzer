"""
军事领域数据采集器
"""
from typing import List
from datetime import datetime
from .base import BaseCollector, ArticleData
from loguru import logger
import feedparser


class MilitaryCollector(BaseCollector):
    """军事领域采集器"""
    
    def __init__(self):
        super().__init__(name="MilitaryCollector", field="military")
        
        # 数据源配置
        self.sources = [
            {
                "name": "参考消息军事",
                "url": "https://www.cankaoxiaoxi.com/military/rss.xml",
                "type": "rss",
            },
            {
                "name": "新浪军事",
                "url": "https://news.sina.com.cn/m/",
                "type": "html",
            },
        ]
    
    async def collect(self, limit: int = 50) -> List[ArticleData]:
        """采集军事新闻"""
        self.log_info(f"开始采集军事新闻，目标数量：{limit}")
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
            # 使用 requests 获取 RSS 内容
            import requests
            response = requests.get(source["url"], headers=self.headers, timeout=10)
            if response.status_code != 200:
                return []
            
            # 解析 RSS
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
        """采集 HTML 页面（模拟数据用于测试）"""
        # 由于反爬，这里使用模拟数据
        # 实际部署时需要使用 Playwright 或调整请求策略
        return self._generate_mock_articles(source["name"], 5)
    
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
    
    def _generate_mock_articles(self, source: str, count: int) -> List[ArticleData]:
        """生成模拟文章（用于测试）"""
        mock_titles = [
            "新型武器装备亮相演习",
            "国防部召开新闻发布会",
            "国际军事合作取得新进展",
            "军事科技自主创新突破",
            "部队实战化训练深入开展",
        ]
        
        articles = []
        for i in range(min(count, len(mock_titles))):
            article = ArticleData(
                title=mock_titles[i],
                url=f"https://example.com/military/{i}",
                source=source,
                field=self.field,
                read_count=1000 * (i + 1),
                comment_count=100 * (i + 1),
                share_count=50 * (i + 1),
            )
            articles.append(article)
        
        return articles

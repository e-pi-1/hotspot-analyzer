"""
金融领域数据采集器
"""
from typing import List
from datetime import datetime
from .base import BaseCollector, ArticleData
import feedparser


class FinanceCollector(BaseCollector):
    """金融领域采集器"""
    
    def __init__(self):
        super().__init__(name="FinanceCollector", field="finance")
        
        # 数据源配置
        self.sources = [
            {
                "name": "新浪财经",
                "url": "https://finance.sina.com.cn/rss/finance.xml",
                "type": "rss",
            },
            {
                "name": "东方财富",
                "url": "https://www.eastmoney.com/",
                "type": "html",
            },
        ]
    
    async def collect(self, limit: int = 50) -> List[ArticleData]:
        """采集金融新闻"""
        self.log_info(f"开始采集金融新闻，目标数量：{limit}")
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
    
    async def _collect_html(self, source: dict) -> List[ArticleData]:
        """采集 HTML 页面（模拟数据）"""
        return self._generate_mock_articles(source["name"], 5)
    
    def _parse_time(self, time_str) -> datetime:
        """解析时间字符串"""
        if not time_str:
            return datetime.now()
        
        formats = [
            "%a, %d %b %Y %H:%M:%S %Z",
            "%Y-%m-%d %H:%M:%S",
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(time_str, fmt)
            except ValueError:
                continue
        
        return datetime.now()
    
    def _generate_mock_articles(self, source: str, count: int) -> List[ArticleData]:
        """生成模拟文章"""
        mock_titles = [
            "央行发布最新货币政策报告",
            "A 股市场今日大幅上涨",
            "国际油价波动影响分析",
            "人民币汇率保持稳定",
            "金融机构支持实体经济力度加大",
        ]
        
        articles = []
        for i in range(min(count, len(mock_titles))):
            article = ArticleData(
                title=mock_titles[i],
                url=f"https://example.com/finance/{i}",
                source=source,
                field=self.field,
                read_count=2000 * (i + 1),
                comment_count=150 * (i + 1),
                share_count=80 * (i + 1),
            )
            articles.append(article)
        
        return articles

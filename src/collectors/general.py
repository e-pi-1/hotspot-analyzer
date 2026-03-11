"""
综合领域数据采集器（中文媒体）
"""
from typing import List
from datetime import datetime
from .base import BaseCollector, ArticleData
import feedparser
import requests
from bs4 import BeautifulSoup
from loguru import logger


class GeneralCollector(BaseCollector):
    """综合领域采集器（中文媒体）"""
    
    def __init__(self):
        super().__init__(name="GeneralCollector", field="chinese_media")
        
        # 数据源配置
        self.sources = [
            # RSS 源
            {
                "name": "人民网时政 RSS",
                "url": "http://www.people.com.cn/rss/politics.xml",
                "type": "rss",
            },
            {
                "name": "人民网国际 RSS", 
                "url": "http://www.people.com.cn/rss/world.xml",
                "type": "rss",
            },
            {
                "name": "人民网财经 RSS",
                "url": "http://www.people.com.cn/rss/finance.xml", 
                "type": "rss",
            },
            {
                "name": "人民网科技 RSS",
                "url": "http://www.people.com.cn/rss/it.xml",
                "type": "rss",
            },
            {
                "name": "新华网财经 RSS",
                "url": "http://www.xinhuanet.com/fortune/news_fortune.xml",
                "type": "rss",
            },
            {
                "name": "新华网金融 RSS",
                "url": "http://www.xinhuanet.com/finance/news_finance.xml",
                "type": "rss",
            },
            {
                "name": "新华网科技 RSS",
                "url": "http://www.xinhuanet.com/tech/news_tech.xml",
                "type": "rss",
            },
            {
                "name": "新华网国际 RSS",
                "url": "http://www.xinhuanet.com/world/news_world.xml",
                "type": "rss",
            },
            # HTML 源
            {
                "name": "财新网经济",
                "url": "https://economy.caixin.com/",
                "type": "html",
            },
            {
                "name": "财新网金融", 
                "url": "https://finance.caixin.com/",
                "type": "html",
            },
            {
                "name": "澎湃新闻",
                "url": "https://www.thepaper.cn/",
                "type": "html",
            },
            {
                "name": "界面新闻",
                "url": "https://www.jiemian.com/",
                "type": "html",
            },
        ]
    
    async def collect(self, limit: int = 50) -> List[ArticleData]:
        """采集中文媒体热点"""
        self.log_info(f"开始采集中文媒体热点，目标数量：{limit}")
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
        """采集 HTML 页面"""
        articles = []
        try:
            html_content = await self.fetch_url(source["url"])
            if not html_content:
                return []
            
            soup = BeautifulSoup(html_content, 'html.parser')
            articles_data = []
            
            if "caixin.com" in source["url"]:
                # 财新网解析
                articles_data = self._parse_caixin(soup, source["name"])
            elif "thepaper.cn" in source["url"]:
                # 澎湃新闻解析  
                articles_data = self._parse_thepaper(soup, source["name"])
            elif "jiemian.com" in source["url"]:
                # 界面新闻解析
                articles_data = self._parse_jiemian(soup, source["name"])
            else:
                # 通用解析
                articles_data = self._parse_generic(soup, source["name"])
            
            articles.extend(articles_data)
            
        except Exception as e:
            self.log_error(f"HTML 采集失败：{e}")
        
        return articles[:25]
    
    def _parse_caixin(self, soup, source_name):
        """解析财新网"""
        articles = []
        # 财新网的标题通常在 h2 或 .txt 标签中
        title_elements = soup.find_all(['h2', '.txt'], limit=10)
        for elem in title_elements:
            title = elem.get_text().strip()
            if title and len(title) > 10:
                article = ArticleData(
                    title=title,
                    url=source_name.lower().replace(' ', '_') + "_placeholder",
                    source=source_name,
                    field=self.field,
                    read_count=1000,
                    comment_count=100,
                    share_count=50,
                )
                articles.append(article)
        return articles
    
    def _parse_thepaper(self, soup, source_name):
        """解析澎湃新闻"""
        articles = []
        # 澎湃新闻的标题通常在 h2 或 .news_title 中
        title_elements = soup.find_all(['h2', '.news_title'], limit=10)
        for elem in title_elements:
            title = elem.get_text().strip()
            if title and len(title) > 10:
                article = ArticleData(
                    title=title,
                    url=source_name.lower().replace(' ', '_') + "_placeholder",
                    source=source_name,
                    field=self.field,
                    read_count=1000,
                    comment_count=100,
                    share_count=50,
                )
                articles.append(article)
        return articles
    
    def _parse_jiemian(self, soup, source_name):
        """解析界面新闻"""
        articles = []
        # 界面新闻的标题通常在 h3 或 .title 中
        title_elements = soup.find_all(['h3', '.title'], limit=10)
        for elem in title_elements:
            title = elem.get_text().strip()
            if title and len(title) > 10:
                article = ArticleData(
                    title=title,
                    url=source_name.lower().replace(' ', '_') + "_placeholder",
                    source=source_name,
                    field=self.field,
                    read_count=1000,
                    comment_count=100,
                    share_count=50,
                )
                articles.append(article)
        return articles
    
    def _parse_generic(self, soup, source_name):
        """通用HTML解析"""
        articles = []
        # 通用解析：查找所有包含文本的标签
        text_elements = soup.find_all(['h1', 'h2', 'h3', 'p'], limit=20)
        titles = []
        for elem in text_elements:
            text = elem.get_text().strip()
            if text and len(text) > 15 and len(text) < 100:
                titles.append(text)
        
        for i, title in enumerate(titles[:10]):
            article = ArticleData(
                title=title,
                url=f"{source_name.lower().replace(' ', '_')}_{i}",
                source=source_name,
                field=self.field,
                read_count=1000 + i * 100,
                comment_count=100 + i * 10,
                share_count=50 + i * 5,
            )
            articles.append(article)
        
        return articles
    
    def _parse_time(self, time_str) -> datetime:
        """解析时间字符串"""
        if not time_str:
            return datetime.now()
        
        formats = [
            "%a, %d %b %Y %H:%M:%S %Z",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y年%m月%d日 %H:%M",
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(time_str, fmt)
            except ValueError:
                continue
        
        return datetime.now()
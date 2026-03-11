"""
军事领域数据采集器
"""
from typing import List
from datetime import datetime
from .base import BaseCollector, ArticleData
from loguru import logger
import feedparser
import requests
from bs4 import BeautifulSoup


class MilitaryCollector(BaseCollector):
    """军事领域采集器"""
    
    def __init__(self):
        super().__init__(name="MilitaryCollector", field="military")
        
        # 数据源配置 - 根据用户提供的数据源
        self.sources = [
            {
                "name": "参考消息军事",
                "url": "https://www.cankaoxiaoxi.com/military/",
                "type": "html",
            },
            {
                "name": "人民网军事", 
                "url": "https://military.people.com.cn/",
                "type": "html",
            },
            {
                "name": "新华网军事",
                "url": "https://www.xinhuanet.com/mil/",
                "type": "html",
            },
            {
                "name": "Reuters World",
                "url": "https://www.reuters.com/world/",
                "type": "html",
            },
            {
                "name": "Reuters Asia Pacific",
                "url": "https://www.reuters.com/world/asia-pacific/",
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
            # 获取网页内容
            content = await self.fetch_url(source["url"])
            if not content:
                return []
            
            soup = BeautifulSoup(content, 'html.parser')
            articles_data = []
            
            # 根据不同网站解析
            if "cankaoxiaoxi" in source["url"]:
                # 参考消息军事
                items = soup.find_all('div', class_='list-item')[:10]
                for item in items:
                    link_elem = item.find('a')
                    if link_elem:
                        title = link_elem.get_text().strip()
                        url = link_elem.get('href')
                        if url and not url.startswith('http'):
                            url = 'https://www.cankaoxiaoxi.com' + url
                        if title and url:
                            articles_data.append({"title": title, "url": url})
            
            elif "people.com.cn" in source["url"]:
                # 人民网军事
                items = soup.find_all('li')[:10]
                for item in items:
                    link_elem = item.find('a')
                    if link_elem:
                        title = link_elem.get_text().strip()
                        url = link_elem.get('href')
                        if url and not url.startswith('http'):
                            url = 'http://military.people.com.cn' + url
                        if title and url:
                            articles_data.append({"title": title, "url": url})
            
            elif "xinhuanet.com" in source["url"]:
                # 新华网军事
                items = soup.find_all('div', class_='item')[:10]
                for item in items:
                    link_elem = item.find('a')
                    if link_elem:
                        title = link_elem.get_text().strip()
                        url = link_elem.get('href')
                        if url and not url.startswith('http'):
                            url = 'https://www.xinhuanet.com' + url
                        if title and url:
                            articles_data.append({"title": title, "url": url})
            
            elif "reuters.com" in source["url"]:
                # 路透社
                items = soup.find_all('div', {'data-testid': 'MediaStoryCard'})[:10]
                for item in items:
                    link_elem = item.find('a')
                    if link_elem:
                        title = link_elem.get_text().strip()
                        url = link_elem.get('href')
                        if url and not url.startswith('http'):
                            url = 'https://www.reuters.com' + url
                        if title and url:
                            articles_data.append({"title": title, "url": url})
            
            # 创建ArticleData对象
            for data in articles_data[:10]:
                article = ArticleData(
                    title=data["title"],
                    url=data["url"],
                    source=source["name"],
                    field=self.field,
                    read_count=1000,
                    comment_count=100,
                    share_count=50,
                )
                articles.append(article)
                
        except Exception as e:
            self.log_error(f"HTML 采集失败：{e}")
        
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
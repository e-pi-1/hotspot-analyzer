"""
综合领域数据采集器（微博、知乎等）
"""
from typing import List
from datetime import datetime
from .base import BaseCollector, ArticleData
import feedparser


class GeneralCollector(BaseCollector):
    """综合领域采集器"""
    
    def __init__(self):
        super().__init__(name="GeneralCollector", field="general")
        
        # 数据源配置
        self.sources = [
            {
                "name": "知乎热榜",
                "url": "https://www.zhihu.com/hot",
                "type": "html",
            },
            {
                "name": "微博热搜",
                "url": "https://s.weibo.com/top/summary",
                "type": "html",
            },
        ]
    
    async def collect(self, limit: int = 50) -> List[ArticleData]:
        """采集综合热点"""
        self.log_info(f"开始采集综合热点，目标数量：{limit}")
        articles = []
        
        async with self:
            for source in self.sources:
                try:
                    items = await self._collect_html(source)
                    articles.extend(items)
                    self.log_info(f"{source['name']} 采集到 {len(items)} 篇")
                except Exception as e:
                    self.log_error(f"采集 {source['name']} 失败：{e}")
                
                if len(articles) >= limit:
                    break
        
        self.log_info(f"采集完成，共获取 {len(articles)} 篇文章")
        return articles[:limit]
    
    async def _collect_html(self, source: dict) -> List[ArticleData]:
        """采集 HTML 页面（模拟数据）"""
        return self._generate_mock_articles(source["name"], 10)
    
    def _generate_mock_articles(self, source: str, count: int) -> List[ArticleData]:
        """生成模拟文章"""
        mock_titles = [
            "今日热点事件引发广泛关注",
            "社会话题持续发酵",
            "最新科技动态发布",
            "文化活动精彩纷呈",
            "民生话题受关注",
            "国际新闻速递",
            "娱乐热点追踪",
            "体育赛事报道",
            "教育话题讨论",
            "健康生活方式",
        ]
        
        articles = []
        for i in range(min(count, len(mock_titles))):
            article = ArticleData(
                title=mock_titles[i],
                url=f"https://example.com/general/{i}",
                source=source,
                field=self.field,
                read_count=5000 * (i + 1),
                comment_count=500 * (i + 1),
                share_count=300 * (i + 1),
            )
            articles.append(article)
        
        return articles

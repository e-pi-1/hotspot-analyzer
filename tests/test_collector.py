"""
采集器测试
"""
import pytest
import asyncio
import sys

sys.path.append("..")

from collectors.base import ArticleData
from collectors.military import MilitaryCollector
from collectors.finance import FinanceCollector
from collectors.ai_tech import AITechCollector


class TestArticleData:
    """测试文章数据模型"""
    
    def test_create_article(self):
        article = ArticleData(
            title="测试文章",
            url="https://example.com/test",
            source="测试源",
            field="test",
            read_count=100,
            comment_count=20,
            share_count=10,
        )
        
        assert article.title == "测试文章"
        assert article.read_count == 100
        assert article.field == "test"
    
    def test_to_dict(self):
        article = ArticleData(
            title="测试",
            url="https://example.com",
            source="源",
            field="test",
        )
        
        data = article.to_dict()
        assert "title" in data
        assert "url" in data
        assert "collected_at" in data


class TestCollectors:
    """测试采集器"""
    
    @pytest.mark.asyncio
    async def test_military_collector(self):
        collector = MilitaryCollector()
        articles = await collector.collect(limit=5)
        assert isinstance(articles, list)
    
    @pytest.mark.asyncio
    async def test_finance_collector(self):
        collector = FinanceCollector()
        articles = await collector.collect(limit=5)
        assert isinstance(articles, list)
    
    @pytest.mark.asyncio
    async def test_ai_collector(self):
        collector = AITechCollector()
        articles = await collector.collect(limit=5)
        assert isinstance(articles, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

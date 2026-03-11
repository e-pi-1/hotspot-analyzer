"""
采集器测试
"""
import pytest
import asyncio
import sys
import os
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.collectors.base import ArticleData, BaseCollector
from src.collectors.military import MilitaryCollector
from src.collectors.finance import FinanceCollector
from src.collectors.ai_tech import AITechCollector
from src.collectors.general import GeneralCollector


class TestArticleData:
    """测试文章数据模型"""
    
    def test_create_article(self):
        """测试创建文章数据"""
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
        assert article.url == "https://example.com/test"
        assert article.source == "测试源"
        assert article.field == "test"
        assert article.read_count == 100
        assert article.comment_count == 20
        assert article.share_count == 10
        assert isinstance(article.collected_at, datetime)
    
    def test_create_article_minimal(self):
        """测试最小化创建文章数据"""
        article = ArticleData(
            title="最小测试",
            url="https://example.com/min",
            source="最小源",
            field="test",
        )
        
        assert article.title == "最小测试"
        assert article.read_count == 0
        assert article.content == ""
        assert article.extra == {}
    
    def test_to_dict(self):
        """测试转换为字典"""
        article = ArticleData(
            title="测试",
            url="https://example.com",
            source="源",
            field="test",
            read_count=100
        )
    
        data = article.to_dict()
        assert isinstance(data, dict)
        assert data["title"] == "测试"
        assert data["url"] == "https://example.com"
        assert data["read_count"] == 100
        assert "collected_at" in data
        assert isinstance(data["collected_at"], str)


class TestBaseCollector:
    """测试基础采集器功能"""
    
    def test_abstract_method(self):
        """测试抽象方法不能实例化"""
        with pytest.raises(TypeError):
            BaseCollector("test", "test")
    
    def test_collector_properties(self):
        """测试采集器属性"""
        # 使用具体的子类来测试
        collector = MilitaryCollector()
        assert collector.name == "MilitaryCollector"
        assert collector.field == "military"


class TestCollectors:
    """测试具体采集器"""
    
    @pytest.mark.asyncio
    async def test_military_collector_basic(self):
        """测试军事采集器基本功能"""
        collector = MilitaryCollector()
        articles = await collector.collect(limit=5)
        assert isinstance(articles, list)
        assert len(articles) > 0
        
        # 验证文章数据结构
        sample = articles[0]
        assert isinstance(sample, ArticleData)
        assert sample.field == "military"
        assert len(sample.title) > 0
        assert sample.url.startswith("http")
    
    @pytest.mark.asyncio
    async def test_finance_collector_basic(self):
        """测试金融采集器基本功能"""
        collector = FinanceCollector()
        articles = await collector.collect(limit=5)
        assert isinstance(articles, list)
        assert len(articles) > 0
        
        sample = articles[0]
        assert isinstance(sample, ArticleData)
        assert sample.field == "finance"
    
    @pytest.mark.asyncio
    async def test_ai_collector_basic(self):
        """测试AI技术采集器基本功能"""
        collector = AITechCollector()
        articles = await collector.collect(limit=5)
        assert isinstance(articles, list)
        assert len(articles) > 0
        
        sample = articles[0]
        assert isinstance(sample, ArticleData)
        assert sample.field == "ai"
    
    @pytest.mark.asyncio
    async def test_general_collector_basic(self):
        """测试综合采集器基本功能"""
        collector = GeneralCollector()
        articles = await collector.collect(limit=5)
        assert isinstance(articles, list)
        assert len(articles) > 0
        
        sample = articles[0]
        assert isinstance(sample, ArticleData)
        assert sample.field == "general"
    
    @pytest.mark.asyncio
    async def test_collector_limit_handling(self):
        """测试采集器数量限制"""
        collector = MilitaryCollector()
        articles = await collector.collect(limit=3)
        assert len(articles) <= 3
    
    @pytest.mark.asyncio
    async def test_collector_consistency(self):
        """测试所有采集器返回数据的一致性"""
        collectors = [
            MilitaryCollector(),
            FinanceCollector(), 
            AITechCollector(),
            GeneralCollector()
        ]
        
        for collector in collectors:
            articles = await collector.collect(limit=2)
            for article in articles:
                # 验证必需字段
                assert hasattr(article, 'title')
                assert hasattr(article, 'url')
                assert hasattr(article, 'source')
                assert hasattr(article, 'field')
                assert hasattr(article, 'collected_at')
                
                # 验证字段类型
                assert isinstance(article.title, str)
                assert isinstance(article.url, str)
                assert isinstance(article.source, str)
                assert isinstance(article.field, str)
                assert isinstance(article.collected_at, datetime)
                
                # 验证字段非空
                assert len(article.title) > 0
                assert len(article.url) > 0
                assert len(article.source) > 0
                assert len(article.field) > 0


class TestCollectorIntegration:
    """集成测试"""
    
    def test_all_collectors_consistency(self):
        """测试所有采集器的一致性"""
        collector_classes = [MilitaryCollector, FinanceCollector, AITechCollector, GeneralCollector]
        
        for collector_class in collector_classes:
            collector = collector_class()
            assert hasattr(collector, 'name')
            assert hasattr(collector, 'field')
            assert callable(getattr(collector, 'collect', None))
    
    @pytest.mark.asyncio
    async def test_collector_performance(self):
        """测试采集器性能（基本可用性）"""
        import time
        
        collector = MilitaryCollector()
        start_time = time.time()
        articles = await collector.collect(limit=5)
        end_time = time.time()
        
        # 基本性能检查：5篇文章应该在10秒内完成
        assert end_time - start_time < 10.0
        assert len(articles) >= 1
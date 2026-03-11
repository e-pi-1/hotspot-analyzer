"""
存储模块测试
"""
import pytest
import sys
import os
from datetime import datetime, timedelta

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.collectors.base import ArticleData
from src.storage.mongodb import MongoDBStorage
from src.storage.redis_cache import RedisCache


class TestArticleDataModel:
    """测试文章数据模型"""
    
    def test_create_valid_article(self):
        """测试创建有效的文章数据"""
        article = ArticleData(
            title="测试文章标题",
            url="https://example.com/test-article",
            source="测试来源",
            field="test",
            read_count=1000,
            comment_count=50,
            share_count=25,
            content="这是测试文章的内容...",
            published_at=datetime.now() - timedelta(hours=2)
        )
        
        assert article.title == "测试文章标题"
        assert article.url == "https://example.com/test-article"
        assert article.source == "测试来源"
        assert article.field == "test"
        assert article.read_count == 1000
        assert article.comment_count == 50
        assert article.share_count == 25
        assert article.content == "这是测试文章的内容..."
        assert isinstance(article.collected_at, datetime)
    
    def test_create_minimal_article(self):
        """测试创建最小化的文章数据"""
        article = ArticleData(
            title="最小文章",
            url="https://min.example.com",
            source="最小来源",
            field="minimal"
        )
        
        assert article.title == "最小文章"
        assert article.read_count == 0
        assert article.comment_count == 0
        assert article.share_count == 0
        assert article.content is None
    
    def test_article_to_dict(self):
        """测试文章转字典"""
        article = ArticleData(
            title="转换测试",
            url="https://convert.example.com",
            source="测试源",
            field="convert",
            read_count=100,
            published_at=datetime(2026, 3, 10, 12, 0, 0)
        )
        
        data = article.to_dict()
        
        # 检查必要字段
        assert "title" in data
        assert "url" in data
        assert "source" in data
        assert "field" in data
        assert "read_count" in data
        assert "collected_at" in data
        
        # 检查值正确性
        assert data["title"] == "转换测试"
        assert data["read_count"] == 100
        
        # 检查时间格式
        assert isinstance(data["collected_at"], str)
        assert isinstance(data["published_at"], str)


class TestMongoDBStorage:
    """测试MongoDB存储"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        self.storage = MongoDBStorage()
        # 使用测试数据库
        self.storage.db_name = "hotspot_test"
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        try:
            # 清理测试数据
            client = self.storage.client
            if client:
                client.drop_database("hotspot_test")
                client.close()
        except Exception:
            pass
    
    def test_mongodb_connection(self):
        """测试MongoDB连接"""
        try:
            self.storage.connect()
            assert self.storage.client is not None
            assert self.storage.db is not None
            self.storage.close()
        except Exception as e:
            # 如果MongoDB未运行，跳过测试但记录警告
            pytest.skip(f"MongoDB未运行: {e}")
    
    @pytest.mark.skip(reason="需要MongoDB服务运行")
    def test_save_single_article(self):
        """测试保存单篇文章"""
        article = ArticleData(
            title="单篇测试",
            url="https://single.example.com",
            source="测试源",
            field="test"
        )
        
        self.storage.connect()
        result = self.storage.save_article(article)
        self.storage.close()
        
        assert result is True
    
    @pytest.mark.skip(reason="需要MongoDB服务运行")
    def test_save_articles_batch(self):
        """测试批量保存文章"""
        articles = [
            ArticleData(title=f"批量测试{i}", url=f"https://batch{i}.example.com", 
                      source="测试源", field="test")
            for i in range(5)
        ]
        
        self.storage.connect()
        count = self.storage.save_articles_batch(articles)
        self.storage.close()
        
        assert count == 5
    
    @pytest.mark.skip(reason="需要MongoDB服务运行")
    def test_get_recent_articles(self):
        """测试获取最近文章"""
        # 先保存一些文章
        articles = [
            ArticleData(title=f"最近文章{i}", url=f"https://recent{i}.example.com", 
                      source="测试源", field="test")
            for i in range(10)
        ]
        
        self.storage.connect()
        self.storage.save_articles_batch(articles)
        
        # 获取最近5篇
        recent = self.storage.get_recent_articles(limit=5)
        self.storage.close()
        
        assert len(recent) == 5
        # 检查是否按时间倒序
        assert recent[0].title == "最近文章9"
    
    @pytest.mark.skip(reason="需要MongoDB服务运行")
    def test_get_articles_by_field(self):
        """测试按领域获取文章"""
        # 保存不同领域的文章
        military_articles = [
            ArticleData(title=f"军事文章{i}", url=f"https://mil{i}.example.com", 
                      source="军事源", field="military")
            for i in range(3)
        ]
        finance_articles = [
            ArticleData(title=f"金融文章{i}", url=f"https://fin{i}.example.com", 
                      source="金融源", field="finance")
            for i in range(2)
        ]
        
        all_articles = military_articles + finance_articles
        
        self.storage.connect()
        self.storage.save_articles_batch(all_articles)
        
        # 获取军事文章
        mil_articles = self.storage.get_articles_by_field("military", limit=10)
        # 获取金融文章
        fin_articles = self.storage.get_articles_by_field("finance", limit=10)
        self.storage.close()
        
        assert len(mil_articles) == 3
        assert len(fin_articles) == 2
        assert all(a.field == "military" for a in mil_articles)
        assert all(a.field == "finance" for a in fin_articles)
    
    @pytest.mark.skip(reason="需要MongoDB服务运行")
    def test_save_hotspot_ranking(self):
        """测试保存热点排行"""
        ranking_data = [
            {
                "article": ArticleData(
                    title="热点文章1",
                    url="https://hot1.example.com",
                    source="热点源",
                    field="test"
                ),
                "hotspot_score": 95.5,
                "keywords": ["关键词1", "关键词2"]
            },
            {
                "article": ArticleData(
                    title="热点文章2", 
                    url="https://hot2.example.com",
                    source="热点源",
                    field="test"
                ),
                "hotspot_score": 87.2,
                "keywords": ["关键词3", "关键词4"]
            }
        ]
        
        self.storage.connect()
        result = self.storage.save_hotspot_ranking("test", ranking_data)
        self.storage.close()
        
        assert result is True


class TestRedisCache:
    """测试Redis缓存"""
    
    def setup_method(self):
        """设置测试"""
        self.cache = RedisCache()
        self.cache.db = 15  # 使用测试数据库
    
    def teardown_method(self):
        """清理测试"""
        try:
            self.cache.connect()
            self.cache.redis_client.flushdb()
            self.cache.close()
        except Exception:
            pass
    
    def test_redis_connection(self):
        """测试Redis连接"""
        try:
            self.cache.connect()
            assert self.cache.redis_client is not None
            self.cache.close()
        except Exception as e:
            # 如果Redis未运行，跳过测试
            pytest.skip(f"Redis未运行: {e}")
    
    @pytest.mark.skip(reason="需要Redis服务运行")
    def test_set_get_hotspot_score(self):
        """测试设置和获取热点分数"""
        self.cache.connect()
        
        # 设置热点分数
        self.cache.set_hotspot_score("test", "https://example.com", 88.5)
        
        # 获取热点分数
        score = self.cache.get_hotspot_score("test", "https://example.com")
        self.cache.close()
        
        assert score == 88.5
    
    @pytest.mark.skip(reason="需要Redis服务运行")  
    def test_hotspot_ranking_operations(self):
        """测试热点排行操作"""
        self.cache.connect()
        
        # 添加多个热点分数
        scores = [
            ("https://hot1.com", 95.0),
            ("https://hot2.com", 87.5),
            ("https://hot3.com", 92.3),
            ("https://hot4.com", 78.9),
            ("https://hot5.com", 85.2)
        ]
        
        for url, score in scores:
            self.cache.set_hotspot_score("test_field", url, score)
        
        # 获取排行（降序）
        ranking = self.cache.get_hotspot_ranking("test_field", 0, 3)
        self.cache.close()
        
        assert len(ranking) == 3
        # 检查是否按分数降序排列
        scores_in_ranking = [item[1] for item in ranking]
        assert scores_in_ranking == sorted(scores_in_ranking, reverse=True)
    
    @pytest.mark.skip(reason="需要Redis服务运行")
    def test_statistics_operations(self):
        """测试统计操作"""
        self.cache.connect()
        
        # 增加采集计数
        self.cache.incr_collect_count("military")
        self.cache.incr_collect_count("finance")
        self.cache.incr_collect_count("military")
        
        # 获取统计数据
        stats = self.cache.get_stats("military")
        total_stats = self.cache.get_total_stats()
        self.cache.close()
        
        assert stats["collect_count"] == 2
        assert total_stats["military"] == 2
        assert total_stats["finance"] == 1
    
    @pytest.mark.skip(reason="需要Redis服务运行")
    def test_ttl_operations(self):
        """测试TTL操作"""
        self.cache.connect()
        
        # 设置带TTL的数据
        self.cache.set_with_ttl("test_key", "test_value", ttl_seconds=1)
        
        # 立即获取
        value = self.cache.get("test_key")
        assert value == "test_value"
        
        # 等待1秒后应该过期
        import time
        time.sleep(1.1)
        expired_value = self.cache.get("test_key")
        self.cache.close()
        
        assert expired_value is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
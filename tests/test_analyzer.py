"""
热点分析引擎测试
"""
import pytest
import sys
import os
from datetime import datetime, timedelta

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.analyzers import HotspotAnalyzer, KeywordExtractor
from src.collectors.base import ArticleData


class TestHotspotAnalyzer:
    """测试热点分析器"""
    
    def setup_method(self):
        self.analyzer = HotspotAnalyzer()
    
    def test_calculate_hotspot_score_basic(self):
        """测试基本热度计算"""
        article = ArticleData(
            title="测试文章",
            url="https://example.com/test",
            source="测试源",
            field="test",
            read_count=1000,
            comment_count=100,
            share_count=50,
            published_at=datetime.now()
        )
        
        score = self.analyzer.calculate_hotspot_score(article)
        assert isinstance(score, float)
        assert score > 0
    
    def test_calculate_hotspot_score_with_time_decay(self):
        """测试时间衰减"""
        # 新文章
        new_article = ArticleData(
            title="新文章",
            url="https://example.com/new",
            source="测试源",
            field="test",
            read_count=1000,
            comment_count=100,
            share_count=50,
            published_at=datetime.now()
        )
        
        # 老文章（7天前）
        old_article = ArticleData(
            title="老文章",
            url="https://example.com/old",
            source="测试源", 
            field="test",
            read_count=1000,
            comment_count=100,
            share_count=50,
            published_at=datetime.now() - timedelta(days=7)
        )
        
        new_score = self.analyzer.calculate_hotspot_score(new_article)
        old_score = self.analyzer.calculate_hotspot_score(old_article)
        
        # 新文章应该比老文章热度高
        assert new_score > old_score
    
    def test_calculate_hotspot_score_zero_interactions(self):
        """测试零互动文章"""
        article = ArticleData(
            title="零互动文章",
            url="https://example.com/zero",
            source="测试源",
            field="test",
            read_count=0,
            comment_count=0,
            share_count=0,
            published_at=datetime.now()
        )
        
        score = self.analyzer.calculate_hotspot_score(article)
        assert score == 0.0
    
    def test_get_field_ranking(self):
        """测试领域排行"""
        articles = [
            ArticleData(
                title=f"文章{i}",
                url=f"https://example.com/{i}",
                source="测试源",
                field="military",
                read_count=1000 + i * 100,
                comment_count=100 + i * 10,
                share_count=50 + i * 5,
                published_at=datetime.now()
            )
            for i in range(5)
        ]
        
        ranking = self.analyzer.get_field_ranking(articles, top_n=3)
        assert len(ranking) == 3
        
        # 验证排序正确（按热度降序）
        scores = [item["hotspot_score"] for item in ranking]
        assert scores == sorted(scores, reverse=True)
    
    def test_get_all_fields_ranking(self):
        """测试所有领域排行"""
        articles = []
        for field in ["military", "finance", "ai_tech", "general"]:
            for i in range(3):
                articles.append(ArticleData(
                    title=f"{field}文章{i}",
                    url=f"https://example.com/{field}/{i}",
                    source="测试源",
                    field=field,
                    read_count=1000 + i * 100,
                    comment_count=100 + i * 10,
                    share_count=50 + i * 5,
                    published_at=datetime.now()
                ))
        
        ranking = self.analyzer.get_all_fields_ranking(articles, top_n=2)
        assert len(ranking) == 4  # 4个领域
        
        for field, items in ranking.items():
            assert len(items) == 2
            # 验证每个领域的排序
            scores = [item["hotspot_score"] for item in items]
            assert scores == sorted(scores, reverse=True)


class TestKeywordExtractor:
    """测试关键词提取器"""
    
    def setup_method(self):
        self.extractor = KeywordExtractor()
    
    def test_extract_single_tfidf(self):
        """测试TF-IDF单文本提取"""
        text = "人工智能机器学习深度学习神经网络计算机视觉自然语言处理"
        keywords = self.extractor.extract(text, method="tfidf", top_k=3)
        
        assert isinstance(keywords, list)
        assert len(keywords) <= 3
        assert all(isinstance(kw, str) for kw in keywords)
    
    def test_extract_single_textrank(self):
        """测试TextRank单文本提取"""
        text = "人工智能机器学习深度学习神经网络计算机视觉自然语言处理"
        keywords = self.extractor.extract(text, method="textrank", top_k=3)
        
        assert isinstance(keywords, list)
        assert len(keywords) <= 3
    
    def test_extract_batch(self):
        """测试批量提取"""
        texts = [
            "人工智能机器学习深度学习",
            "金融科技区块链数字货币",
            "军事装备武器系统"
        ]
        
        keywords = self.extractor.extract_batch(texts, method="tfidf", top_k=2)
        assert isinstance(keywords, list)
        assert len(keywords) >= 2  # 可能有重复词被去重
    
    def test_extract_empty_text(self):
        """测试空文本"""
        keywords = self.extractor.extract("", method="tfidf", top_k=3)
        assert keywords == []
    
    def test_extract_short_text(self):
        """测试短文本"""
        keywords = self.extractor.extract("AI", method="tfidf", top_k=3)
        assert isinstance(keywords, list)
    
    def test_invalid_method(self):
        """测试无效方法"""
        text = "测试文本"
        with pytest.raises(ValueError):
            self.extractor.extract(text, method="invalid", top_k=3)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
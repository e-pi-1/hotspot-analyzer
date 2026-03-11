"""
pytest 配置文件
"""
import pytest
import sys
import os
from unittest.mock import Mock, patch

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

@pytest.fixture
def mock_article_data():
    """模拟文章数据"""
    from src.collectors.base import ArticleData
    return ArticleData(
        title="测试文章标题",
        url="https://example.com/test-article",
        source="测试来源",
        field="test",
        read_count=1000,
        comment_count=50,
        share_count=25,
        content="这是一个测试文章的内容，用于单元测试。"
    )

@pytest.fixture
def mock_articles_list():
    """模拟文章列表"""
    from src.collectors.base import ArticleData
    articles = []
    for i in range(10):
        article = ArticleData(
            title=f"测试文章 {i}",
            url=f"https://example.com/article-{i}",
            source="测试来源",
            field="military" if i < 3 else "finance" if i < 6 else "ai_tech",
            read_count=1000 + i * 100,
            comment_count=50 + i * 5,
            share_count=25 + i * 2,
            content=f"这是第{i}篇测试文章的内容。" * 10
        )
        articles.append(article)
    return articles

@pytest.fixture
def mock_mongodb_client():
    """模拟 MongoDB 客户端"""
    mock_client = Mock()
    mock_db = Mock()
    mock_collection = Mock()
    
    mock_client.__getitem__.return_value = mock_db
    mock_db.__getitem__.return_value = mock_collection
    
    return mock_client

@pytest.fixture
def mock_redis_client():
    """模拟 Redis 客户端"""
    mock_client = Mock()
    return mock_client

@pytest.fixture
def mock_feishu_client():
    """模拟飞书客户端"""
    mock_client = Mock()
    mock_client.get_tenant_access_token.return_value = "mock_token"
    return mock_client

@pytest.fixture
def sample_hotspot_ranking():
    """模拟热点排行数据"""
    return {
        "military": [
            {"article": Mock(title="军事新闻1", url="url1"), "hotspot_score": 95.5},
            {"article": Mock(title="军事新闻2", url="url2"), "hotspot_score": 87.2}
        ],
        "finance": [
            {"article": Mock(title="财经新闻1", url="url3"), "hotspot_score": 92.1}
        ]
    }
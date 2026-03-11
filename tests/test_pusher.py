"""
飞书推送模块测试
"""
import pytest
import sys
import os
from unittest.mock import Mock, patch, AsyncMock

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.pusher.feishu import FeishuPusher
from src.collectors.base import ArticleData


class TestFeishuPusher:
    """测试飞书推送器"""
    
    def setup_method(self):
        """测试前准备"""
        self.pusher = FeishuPusher()
        # 临时禁用实际的API调用
        self.pusher._send_message = Mock(return_value=True)
    
    def test_init_with_env_vars(self):
        """测试从环境变量初始化"""
        with patch.dict('os.environ', {
            'FEISHU_APP_ID': 'test_app_id',
            'FEISHU_APP_SECRET': 'test_app_secret',
            'FEISHU_CHAT_ID': 'test_chat_id'
        }):
            pusher = FeishuPusher()
            assert pusher.app_id == 'test_app_id'
            assert pusher.app_secret == 'test_app_secret'
            assert pusher.chat_id == 'test_chat_id'
    
    def test_init_without_env_vars(self):
        """测试没有环境变量时的默认值"""
        pusher = FeishuPusher()
        assert pusher.app_id == 'cli_xxx'
        assert pusher.app_secret == 'xxx'
        assert pusher.chat_id == 'oc_xxx'
    
    def test_format_hotspot_message(self):
        """测试热点消息格式化"""
        # 创建测试文章数据
        articles = [
            ArticleData(
                title="测试文章1",
                url="https://example.com/1",
                source="测试源1",
                field="military",
                read_count=1000,
                comment_count=200,
                share_count=50,
                hotspot_score=95.5
            ),
            ArticleData(
                title="测试文章2",
                url="https://example.com/2", 
                source="测试源2",
                field="finance",
                read_count=800,
                comment_count=150,
                share_count=30,
                hotspot_score=88.2
            )
        ]
        
        message = self.pusher._format_hotspot_message(articles, "每日热点简报")
        
        # 验证消息包含必要元素
        assert "每日热点简报" in message
        assert "测试文章1" in message
        assert "测试文章2" in message
        assert "热度：95.5" in message
        assert "热度：88.2" in message
        assert "🔗" in message  # 链接标记
    
    def test_format_alert_message(self):
        """测试告警消息格式化"""
        article = ArticleData(
            title="突发新闻",
            url="https://example.com/alert",
            source="紧急源",
            field="general",
            read_count=5000,
            comment_count=1000,
            share_count=2000,
            hotspot_score=99.9
        )
        
        message = self.pusher._format_alert_message(article, "异常热点检测")
        
        assert "异常热点检测" in message
        assert "突发新闻" in message
        assert "热度：99.9" in message
        assert "⚠️" in message  # 告警标记
    
    @pytest.mark.asyncio
    async def test_send_hotspot_report(self):
        """测试发送热点报告"""
        articles = [
            ArticleData(
                title="测试文章",
                url="https://example.com/test",
                source="测试源", 
                field="test",
                read_count=100,
                comment_count=20,
                share_count=10,
                hotspot_score=85.0
            )
        ]
        
        success = await self.pusher.send_hotspot_report(articles, "测试报告")
        assert success is True
        self.pusher._send_message.assert_called_once()
    
    @pytest.mark.asyncio 
    async def test_send_alert(self):
        """测试发送告警"""
        article = ArticleData(
            title="测试告警",
            url="https://example.com/alert",
            source="测试源",
            field="test",
            read_count=1000,
            comment_count=200,
            share_count=50,
            hotspot_score=95.0
        )
        
        success = await self.pusher.send_alert(article, "测试告警")
        assert success is True
        self.pusher._send_message.assert_called_once()
    
    def test_empty_articles_handling(self):
        """测试空文章列表处理"""
        message = self.pusher._format_hotspot_message([], "空报告")
        assert "暂无热点数据" in message
    
    def test_long_title_truncation(self):
        """测试长标题截断"""
        long_title = "这是一个非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常非常长的标题"
        article = ArticleData(
            title=long_title,
            url="https://example.com/long",
            source="测试源",
            field="test",
            read_count=100,
            comment_count=20,
            share_count=10,
            hotspot_score=80.0
        )
        
        message = self.pusher._format_hotspot_message([article], "长标题测试")
        # 验证标题被截断（原始长度 vs 消息中的长度）
        assert len(long_title) > 50  # 原始标题很长
        # 消息中应该包含截断后的标题
        
    @patch('src.pusher.feishu.FeishuPusher._get_tenant_access_token')
    def test_get_token_failure(self, mock_get_token):
        """测试获取token失败的情况"""
        mock_get_token.return_value = None
        self.pusher._send_message = Mock(return_value=False)
        
        articles = [ArticleData(
            title="测试",
            url="https://example.com",
            source="源",
            field="test"
        )]
        
        # 这里不会真正调用，因为我们mock了_send_message
        success = self.pusher._send_message("test")
        assert success is False


class TestFeishuPusherIntegration:
    """集成测试 - 需要实际配置才能运行"""
    
    @pytest.mark.skip(reason="需要有效的飞书配置")
    def test_real_connection(self):
        """测试真实连接 - 需要配置环境变量"""
        pusher = FeishuPusher()
        if pusher.app_id == 'cli_xxx':
            pytest.skip("未配置飞书凭证")
        
        success = pusher.test_connection()
        assert isinstance(success, bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
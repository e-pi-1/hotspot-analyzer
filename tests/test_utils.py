"""
工具函数测试
"""
import pytest
import sys
import os
from datetime import datetime, timezone

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.utils.text import clean_html, extract_text_from_html, truncate_text
from src.utils.time import parse_datetime, format_duration, is_recent
from src.utils.url import normalize_url, is_valid_url, extract_domain


class TestTextUtils:
    """测试文本处理工具"""
    
    def test_clean_html(self):
        """测试HTML清理"""
        # 基本HTML标签清理
        html = "<p>Hello <b>world</b>!</p>"
        cleaned = clean_html(html)
        assert cleaned == "Hello world!"
        
        # 复杂HTML
        complex_html = """
        <div class="content">
            <h1>Title</h1>
            <p>Paragraph with <a href="#">link</a> and <em>emphasis</em>.</p>
            <script>alert('xss')</script>
        </div>
        """
        cleaned = clean_html(complex_html)
        assert "Title" in cleaned
        assert "Paragraph with link and emphasis." in cleaned
        assert "<script>" not in cleaned
        
        # 空输入
        assert clean_html("") == ""
        assert clean_html(None) == ""
        
        # 非字符串输入
        assert clean_html(123) == "123"
    
    def test_extract_text_from_html(self):
        """测试从HTML提取纯文本"""
        html = "<div><p>First paragraph.</p><p>Second paragraph.</p></div>"
        text = extract_text_from_html(html)
        assert "First paragraph." in text
        assert "Second paragraph." in text
        assert "\n" in text  # 应该保留段落分隔
        
        # 空输入
        assert extract_text_from_html("") == ""
        assert extract_text_from_html(None) == ""
    
    def test_truncate_text(self):
        """测试文本截断"""
        text = "This is a long text that needs to be truncated."
        
        # 正常截断
        truncated = truncate_text(text, max_length=20)
        assert len(truncated) <= 20
        assert truncated.endswith("...")
        
        # 不需要截断
        short_text = "Short"
        truncated = truncate_text(short_text, max_length=20)
        assert truncated == short_text
        
        # 边界情况
        assert truncate_text("", max_length=10) == ""
        assert truncate_text("Exact length", max_length=12) == "Exact length"
        
        # 自定义后缀
        truncated = truncate_text(text, max_length=20, suffix="[more]")
        assert truncated.endswith("[more]")


class TestTimeUtils:
    """测试时间处理工具"""
    
    def test_parse_datetime(self):
        """测试日期时间解析"""
        # ISO格式
        iso_str = "2026-03-10T15:30:45+08:00"
        dt = parse_datetime(iso_str)
        assert isinstance(dt, datetime)
        assert dt.year == 2026
        assert dt.month == 3
        assert dt.hour == 15
        
        # 时间戳
        timestamp = 1773153045  # 2026-03-10 15:30:45 UTC
        dt = parse_datetime(timestamp)
        assert isinstance(dt, datetime)
        assert dt.timestamp() == timestamp
        
        # 字符串数字
        dt = parse_datetime("1773153045")
        assert isinstance(dt, datetime)
        
        # 无效输入
        assert parse_datetime("") is None
        assert parse_datetime("invalid") is None
        assert parse_datetime(None) is None
    
    def test_format_duration(self):
        """测试持续时间格式化"""
        # 秒数格式化
        assert format_duration(3661) == "1h 1m 1s"
        assert format_duration(3600) == "1h"
        assert format_duration(61) == "1m 1s"
        assert format_duration(30) == "30s"
        
        # 边界情况
        assert format_duration(0) == "0s"
        assert format_duration(-1) == "0s"
    
    def test_is_recent(self):
        """测试是否为近期时间"""
        now = datetime.now(timezone.utc)
        
        # 最近1小时内
        recent_dt = now.replace(second=now.second - 30 * 60)  # 30分钟前
        assert is_recent(recent_dt, hours=1) == True
        
        # 超过1小时
        old_dt = now.replace(second=now.second - 2 * 60 * 60)  # 2小时前  
        assert is_recent(old_dt, hours=1) == False
        
        # 默认24小时
        yesterday = now.replace(day=now.day - 1)
        assert is_recent(yesterday) == True  # 如果在24小时内
        
        # 无效输入
        assert is_recent(None) == False
        assert is_recent("invalid") == False


class TestUrlUtils:
    """测试URL处理工具"""
    
    def test_normalize_url(self):
        """测试URL标准化"""
        # 基本标准化
        url = "https://example.com/path?param=value&other=1"
        normalized = normalize_url(url)
        assert normalized == url  # 已经是标准格式
        
        # 去除尾部斜杠
        url_with_slash = "https://example.com/path/"
        normalized = normalize_url(url_with_slash)
        assert normalized == "https://example.com/path"
        
        # 处理协议
        http_url = "http://example.com"
        normalized = normalize_url(http_url)
        assert normalized == http_url  # 保持原协议
        
        # 空输入
        assert normalize_url("") == ""
        assert normalize_url(None) == ""
    
    def test_is_valid_url(self):
        """测试URL有效性验证"""
        # 有效URL
        assert is_valid_url("https://example.com") == True
        assert is_valid_url("http://example.com/path") == True
        assert is_valid_url("https://sub.example.com:8080/path?query=value") == True
        
        # 无效URL
        assert is_valid_url("") == False
        assert is_valid_url("not-a-url") == False
        assert is_valid_url("ftp://example.com") == False  # 只支持http/https
        assert is_valid_url(None) == False
        
        # 边界情况
        assert is_valid_url("https://") == False
        assert is_valid_url("https://.") == False
    
    def test_extract_domain(self):
        """测试域名提取"""
        # 基本域名提取
        assert extract_domain("https://www.example.com/path") == "example.com"
        assert extract_domain("http://sub.example.com:8080") == "example.com"
        assert extract_domain("https://example.com") == "example.com"
        
        # 特殊情况
        assert extract_domain("https://localhost:3000") == "localhost"
        assert extract_domain("https://192.168.1.1") == "192.168.1.1"
        
        # 无效URL
        assert extract_domain("") == ""
        assert extract_domain("not-a-url") == ""
        assert extract_domain(None) == ""


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
"""
增强版飞书消息推送 - 支持中文翻译和出处标记
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta
from loguru import logger
import requests
import sys
import os
import json

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT_DIR)

from config.settings import settings


class FeishuPusherEnhanced:
    """增强版飞书消息推送"""
    
    def __init__(self):
        self.app_id = settings.FEISHU_APP_ID
        self.app_secret = settings.FEISHU_APP_SECRET
        self.receive_id = settings.FEISHU_CHAT_ID
        self.access_token = None
        self.token_expire_time = None
    
    def get_access_token(self) -> str:
        """获取访问令牌"""
        if self.access_token and self.token_expire_time:
            if datetime.now() < self.token_expire_time:
                return self.access_token
        
        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        payload = {"app_id": self.app_id, "app_secret": self.app_secret}
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("code") == 0:
                self.access_token = data["tenant_access_token"]
                self.token_expire_time = datetime.now() + timedelta(seconds=7200 - 600)
                logger.info("飞书访问令牌获取成功")
                return self.access_token
            else:
                logger.error(f"获取飞书令牌失败：{data}")
                raise Exception(f"Feishu API error: {data}")
        except Exception as e:
            logger.error(f"获取飞书令牌异常：{e}")
            raise
    
    def translate_to_chinese(self, text: str) -> str:
        """简单翻译到中文（实际项目中可集成翻译API）"""
        # 这里使用简单的关键词替换作为示例
        # 实际项目中可以集成 Google Translate API、DeepL API 或其他翻译服务
        translations = {
            "Federal Reserve": "美联储",
            "Board": "委员会",
            "announces": "宣布",
            "termination": "终止",
            "enforcement": "执法",
            "approval": "批准",
            "notice": "通知",
            "Agencies": "监管机构",
            "clarify": "澄清",
            "capital": "资本",
            "treatment": "处理",
            "tokenized": "代币化",
            "assets": "资产",
            "method": "方法",
            "planning": "规划",
            "complex": "复杂",
            "visual": "视觉",
            "tasks": "任务",
            "Questions": "问题",
            "Building": "构建",
            "predictive": "预测性",
            "models": "模型",
            "characterize": "描述",
            "sensing": "传感",
            "innovations": "创新",
            "bridge": "桥梁",
            "technology": "技术"
        }
        
        translated = text
        for en, zh in translations.items():
            translated = translated.replace(en, zh)
        
        return translated
    
    def format_article_title(self, title: str, source: str) -> str:
        """格式化文章标题，包含出处"""
        # 简单的中文检测
        if any('\u4e00' <= char <= '\u9fff' for char in title):
            # 已经是中文，直接添加出处
            return f"{title} [{source}]"
        else:
            # 英文标题，翻译并添加出处
            translated = self.translate_to_chinese(title)
            return f"{translated} [{source}]"
    
    def send_text_message(self, content: str, receive_id: str = None, receive_id_type: str = "open_id"):
        """发送文本消息"""
        receive_id = receive_id or self.receive_id
        if not receive_id:
            logger.warning("未配置飞书接收ID，跳过推送")
            return False
        
        token = self.get_access_token()
        url = "https://open.feishu.cn/open-apis/im/v1/messages"
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        payload = {
            "receive_id": receive_id, 
            "msg_type": "text", 
            "content": json.dumps({"text": content})
        }
        params = {"receive_id_type": receive_id_type}
        
        try:
            response = requests.post(url, headers=headers, json=payload, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("code") == 0:
                logger.info("飞书消息发送成功")
                return True
            else:
                logger.error(f"发送飞书消息失败：{data}")
                return False
        except Exception as e:
            logger.error(f"发送飞书消息异常：{e}")
            return False
    
    def send_hotspot_report_with_translation(self, ranking_data: Dict[str, List[Dict]], date: datetime = None):
        """发送带中文翻译和出处标记的热点简报"""
        date = date or datetime.now()
        date_str = date.strftime("%Y-%m-%d %H:%M")
        
        lines = [f"🔥 热点简报 - {date_str}\n"]
        
        # 领域名称映射
        field_names = {
            "ai": "AI技术", 
            "economy": "经济金融", 
            "military": "军事", 
            "chinese_media": "中文媒体"
        }
        
        for field, items in ranking_data.items():
            if not items:
                continue
            
            field_name = field_names.get(field, field)
            lines.append(f"【{field_name} TOP3】")
            
            for i, item in enumerate(items[:3], 1):
                article = item.get("article", {})
                score = item.get("hotspot_score", 0)
                
                # 获取标题和来源
                if hasattr(article, 'get'):
                    title = article.get("title", "无标题")
                    source = article.get("source", "未知来源")
                else:
                    title = getattr(article, 'title', '无标题')
                    source = getattr(article, 'source', '未知来源')
                
                # 格式化标题（翻译+出处）
                formatted_title = self.format_article_title(title, source)
                
                fire_count = min(5, max(1, int(score / 20)))
                fire = "🔥" * fire_count
                
                lines.append(f"{i}. {formatted_title} {fire} ({score})")
            
            lines.append("")
        
        lines.append("📊 详细报告：查看 Dashboard")
        
        content = "\n".join(lines)
        # 检查接收ID类型
        receive_id_type = "open_id" if self.receive_id.startswith("ou_") else "chat_id"
        return self.send_text_message(content, receive_id_type=receive_id_type)
    
    def test_connection(self) -> bool:
        """测试连接"""
        try:
            receive_id_type = "open_id" if self.receive_id.startswith("ou_") else "chat_id"
            return self.send_text_message("👋 热点分析系统测试消息（带翻译功能）", receive_id_type=receive_id_type)
        except Exception as e:
            logger.error(f"测试连接失败：{e}")
            return False
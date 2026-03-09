"""
飞书消息推送
"""
from typing import List, Dict, Any
from datetime import datetime
from loguru import logger
import requests
import sys

sys.path.append(".")
from config.settings import settings


class FeishuPusher:
    """飞书消息推送"""
    
    def __init__(self):
        self.app_id = settings.FEISHU_APP_ID
        self.app_secret = settings.FEISHU_APP_SECRET
        self.chat_id = settings.FEISHU_CHAT_ID
        self.access_token = None
        self.token_expire_time = None
    
    def get_access_token(self) -> str:
        """获取访问令牌"""
        # 如果令牌未过期，直接返回
        if self.access_token and self.token_expire_time:
            if datetime.now() < self.token_expire_time:
                return self.access_token
        
        # 请求新令牌
        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        payload = {
            "app_id": self.app_id,
            "app_secret": self.app_secret,
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("code") == 0:
                self.access_token = data["tenant_access_token"]
                # 令牌有效期 2 小时，提前 10 分钟刷新
                self.token_expire_time = datetime.now() + timedelta(seconds=7200 - 600)
                logger.info("飞书访问令牌获取成功")
                return self.access_token
            else:
                logger.error(f"获取飞书令牌失败：{data}")
                raise Exception(f"Feishu API error: {data}")
        except Exception as e:
            logger.error(f"获取飞书令牌异常：{e}")
            raise
    
    def send_text_message(self, content: str, chat_id: str = None):
        """发送文本消息"""
        chat_id = chat_id or self.chat_id
        if not chat_id:
            logger.warning("未配置飞书 Chat ID，跳过推送")
            return False
        
        token = self.get_access_token()
        url = "https://open.feishu.cn/open-apis/im/v1/messages"
        
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        
        payload = {
            "receive_id": chat_id,
            "msg_type": "text",
            "content": {"text": content},
        }
        
        params = {"receive_id_type": "chat_id"}
        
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
    
    def send_hotspot_report(
        self,
        ranking_data: Dict[str, List[Dict]],
        date: datetime = None
    ):
        """发送热点简报"""
        date = date or datetime.now()
        date_str = date.strftime("%Y-%m-%d %H:%M")
        
        # 构建消息内容
        lines = [f"🔥 热点简报 - {date_str}\n"]
        
        field_names = {
            "military": "军事",
            "finance": "金融",
            "ai": "AI",
            "general": "综合",
        }
        
        for field, items in ranking_data.items():
            if not items:
                continue
            
            field_name = field_names.get(field, field)
            lines.append(f"【{field_name} TOP3】")
            
            for i, item in enumerate(items[:3], 1):
                article = item.get("article", {})
                score = item.get("hotspot_score", 0)
                title = article.get("title", "无标题")
                
                # 热度图标
                fire_count = min(5, max(1, int(score / 20)))
                fire = "🔥" * fire_count
                
                lines.append(f"{i}. {title} {fire} ({score})")
            
            lines.append("")
        
        lines.append("📊 详细报告：查看 Dashboard")
        
        content = "\n".join(lines)
        return self.send_text_message(content)
    
    def test_connection(self) -> bool:
        """测试连接"""
        try:
            return self.send_text_message("👋 热点分析系统测试消息")
        except Exception as e:
            logger.error(f"测试连接失败：{e}")
            return False


# 需要导入 timedelta
from datetime import timedelta

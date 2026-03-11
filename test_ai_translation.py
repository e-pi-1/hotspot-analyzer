#!/usr/bin/env python3
"""
测试大模型翻译功能
"""
import asyncio
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.pusher.feishu_ai_translate import FeishuPusherAITranslate


async def test_ai_translation():
    """测试AI翻译功能"""
    print("🔍 测试大模型翻译功能...")
    
    pusher = FeishuPusherAITranslate()
    
    # 测试英文标题翻译
    test_titles = [
        "A better method for planning complex visual tasks",
        "Federal Reserve Board announces termination of enforcement actions",
        "How Joseph Paradiso's sensing innovations bridge the arts, medicine, and ecology"
    ]
    
    print("\n📝 翻译测试:")
    for i, title in enumerate(test_titles, 1):
        translated = await pusher.translate_to_chinese(title)
        print(f"{i}. 原文: {title}")
        print(f"   翻译: {translated}")
        print()
    
    # 测试简报推送
    print("📤 测试AI翻译简报推送...")
    sample_ranking = {
        "ai": [
            {
                "article": {
                    "title": "A better method for planning complex visual tasks",
                    "source": "MIT News - Artificial Intelligence"
                },
                "hotspot_score": 85.5
            }
        ],
        "economy": [
            {
                "article": {
                    "title": "Federal Reserve Board announces termination of enforcement actions",
                    "source": "Federal Reserve - All Press Releases"
                },
                "hotspot_score": 92.3
            }
        ],
        "chinese_media": [
            {
                "article": {
                    "title": "学习卡丨“人不负青山，青山定不负人”",
                    "source": "人民网时政 RSS"
                },
                "hotspot_score": 78.9
            }
        ]
    }
    
    success = await pusher.send_hotspot_report_with_ai_translation(sample_ranking)
    if success:
        print("✅ AI翻译简报推送成功！")
        print("📱 请检查你的飞书私聊消息")
    else:
        print("❌ AI翻译简报推送失败！")


if __name__ == "__main__":
    asyncio.run(test_ai_translation())
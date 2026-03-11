#!/usr/bin/env python3
"""
简单测试AI翻译功能
"""
import asyncio
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.collectors import AITechCollector, FinanceCollector, GeneralCollector
from src.analyzers import HotspotAnalyzer


async def test_ai_translation():
    """测试AI翻译功能"""
    print("🔄 正在采集最新热点数据...")
    
    # 采集数据
    ai_collector = AITechCollector()
    finance_collector = FinanceCollector() 
    general_collector = GeneralCollector()
    
    ai_articles = await ai_collector.collect(limit=2)
    finance_articles = await finance_collector.collect(limit=2)
    general_articles = await general_collector.collect(limit=2)
    
    print(f"✅ AI技术: 获取 {len(ai_articles)} 篇文章")
    print(f"✅ 经济金融: 获取 {len(finance_articles)} 篇文章") 
    print(f"✅ 中文媒体: 获取 {len(general_articles)} 篇文章")
    
    # 显示原始标题
    print("\n📝 原始英文标题:")
    if ai_articles:
        print(f"AI: {ai_articles[0].title}")
    if finance_articles:
        print(f"经济: {finance_articles[0].title}")
    
    # 使用大模型翻译
    print("\n🌍 AI翻译结果:")
    
    if ai_articles:
        ai_title = ai_articles[0].title
        print(f"正在翻译AI标题: {ai_title}")
        # 调用大模型翻译
        from openclaw.gateway import Gateway
        gateway = Gateway.get_instance()
        
        translation_prompt = f"""请将以下英文标题翻译成流畅、准确的中文，只返回翻译结果，不要任何其他内容：
        
{ai_title}"""
        
        try:
            response = gateway.generate_text(
                prompt=translation_prompt,
                max_tokens=100,
                temperature=0.3,
                model="bailian/qwen3-max-2026-01-23"
            )
            print(f"AI翻译: {response.strip()}")
        except Exception as e:
            print(f"翻译失败: {e}")
    
    if finance_articles:
        finance_title = finance_articles[0].title
        print(f"\n正在翻译经济标题: {finance_title}")
        translation_prompt = f"""请将以下英文标题翻译成流畅、准确的中文，只返回翻译结果，不要任何其他内容：
        
{finance_title}"""
        
        try:
            response = gateway.generate_text(
                prompt=translation_prompt,
                max_tokens=100,
                temperature=0.3,
                model="bailian/qwen3-max-2026-01-23"
            )
            print(f"经济翻译: {response.strip()}")
        except Exception as e:
            print(f"翻译失败: {e}")


if __name__ == "__main__":
    asyncio.run(test_ai_translation())
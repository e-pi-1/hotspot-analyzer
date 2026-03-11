#!/usr/bin/env python3
"""
测试真实数据采集
"""
import asyncio
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from src.collectors import AITechCollector, FinanceCollector, MilitaryCollector, GeneralCollector
from src.analyzers import HotspotAnalyzer
from src.pusher import FeishuPusher


async def test_real_data():
    """测试真实数据采集"""
    print("🔍 测试真实数据采集...")
    
    # AI技术
    print("\n🤖 AI技术领域:")
    ai_collector = AITechCollector()
    ai_articles = await ai_collector.collect(limit=5)
    print(f"   ✅ 获取 {len(ai_articles)} 篇文章")
    if ai_articles:
        print(f"   📄 示例: {ai_articles[0].title[:60]}...")
    
    # 经济/金融
    print("\n💰 经济/金融领域:")
    finance_collector = FinanceCollector()
    finance_articles = await finance_collector.collect(limit=5)
    print(f"   ✅ 获取 {len(finance_articles)} 篇文章")
    if finance_articles:
        print(f"   📄 示例: {finance_articles[0].title[:60]}...")
    
    # 中文媒体
    print("\n📰 中文媒体领域:")
    general_collector = GeneralCollector()
    general_articles = await general_collector.collect(limit=5)
    print(f"   ✅ 获取 {len(general_articles)} 篇文章")
    if general_articles:
        print(f"   📄 示例: {general_articles[0].title[:60]}...")
    
    # 热点分析
    print("\n🧠 热点分析:")
    all_articles = ai_articles + finance_articles + general_articles
    analyzer = HotspotAnalyzer()
    ranking = analyzer.get_all_fields_ranking(all_articles, top_n=3)
    
    for field, items in ranking.items():
        if items:
            print(f"\n   {field.upper()} TOP3:")
            for i, item in enumerate(items[:3], 1):
                article = item["article"]
                score = item["hotspot_score"]
                print(f"   {i}. {article.title[:50]}... (热度: {score:.2f})")
    
    # 飞书推送测试
    print("\n📤 飞书推送测试:")
    pusher = FeishuPusher()
    success = pusher.send_hotspot_report(ranking)
    if success:
        print("   ✅ 飞书推送成功！")
    else:
        print("   ❌ 飞书推送失败")
    
    print("\n✅ 真实数据测试完成！")


if __name__ == "__main__":
    asyncio.run(test_real_data())
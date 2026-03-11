#!/usr/bin/env python3
"""
测试增强版热点简报（含中文翻译和出处标记）
"""
import asyncio
import sys
import os
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from src.collectors import AITechCollector, FinanceCollector, GeneralCollector
from src.analyzers import HotspotAnalyzer
from src.pusher.feishu_enhanced import FeishuPusherEnhanced


async def test_enhanced_report():
    """测试增强版热点简报"""
    print("🔄 正在采集最新热点数据...")
    
    # 采集数据
    collectors = [
        AITechCollector(),
        FinanceCollector(), 
        GeneralCollector()
    ]
    
    all_articles = []
    for collector in collectors:
        try:
            articles = await collector.collect(limit=5)
            all_articles.extend(articles)
            print(f"✅ {collector.name}: 获取 {len(articles)} 篇文章")
        except Exception as e:
            print(f"❌ {collector.name} 采集失败: {e}")
    
    if not all_articles:
        print("❌ 未获取到任何文章数据")
        return
    
    # 分析热点
    print("🧠 正在分析热点...")
    analyzer = HotspotAnalyzer()
    ranking = analyzer.get_all_fields_ranking(all_articles, top_n=5)
    
    # 推送增强版简报
    print("📤 正在推送增强版飞书简报（含中文翻译和出处）...")
    pusher = FeishuPusherEnhanced()
    success = pusher.send_hotspot_report_with_translation(ranking)
    
    if success:
        print("✅ 飞书简报推送成功！")
        print("📱 请检查你的飞书私聊消息")
    else:
        print("❌ 飞书简报推送失败！")


if __name__ == "__main__":
    asyncio.run(test_enhanced_report())
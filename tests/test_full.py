"""
完整功能测试
"""
import asyncio
import sys
import os
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.collectors import MilitaryCollector, FinanceCollector, AITechCollector, GeneralCollector
from src.analyzers import HotspotAnalyzer, KeywordExtractor
from src.storage import MongoDBStorage, RedisCache
from src.pusher import FeishuPusher


async def test_collectors():
    """测试采集器"""
    print("\n" + "=" * 60)
    print("📥 测试数据采集模块")
    print("=" * 60)
    
    collectors = [
        MilitaryCollector(),
        FinanceCollector(),
        AITechCollector(),
        GeneralCollector(),
    ]
    
    all_articles = []
    
    for collector in collectors:
        print(f"\n🔍 测试 {collector.name}...")
        try:
            articles = await collector.collect(limit=5)
            print(f"   ✅ 采集成功：{len(articles)} 篇文章")
            
            if articles:
                sample = articles[0]
                print(f"   📄 示例：{sample.title[:50]}...")
                print(f"   🔗 链接：{sample.url}")
            
            all_articles.extend(articles)
        except Exception as e:
            print(f"   ❌ 采集失败：{e}")
    
    print(f"\n📊 总计采集：{len(all_articles)} 篇文章")
    return all_articles


def test_analyzer(articles):
    """测试分析引擎"""
    print("\n" + "=" * 60)
    print("🧠 测试热点分析模块")
    print("=" * 60)
    
    if not articles:
        print("⚠️  无文章数据，跳过分析测试")
        return {}
    
    analyzer = HotspotAnalyzer()
    
    # 测试热度计算
    print("\n📈 测试热度计算...")
    sample = articles[0]
    score = analyzer.calculate_hotspot_score(sample)
    print(f"   ✅ 示例文章热度：{score}")
    
    # 测试领域排行
    print("\n🏆 测试领域排行...")
    ranking = analyzer.get_all_fields_ranking(articles, top_n=5)
    
    for field, items in ranking.items():
        if items:
            print(f"\n   {field.upper()} TOP3:")
            for i, item in enumerate(items[:3], 1):
                article = item["article"]
                score = item["hotspot_score"]
                print(f"   {i}. {article.title[:40]} (热度：{score})")
    
    # 测试关键词提取
    print("\n🔑 测试关键词提取...")
    keyword_extractor = KeywordExtractor()
    
    # 合并文章内容
    texts = [a.content for a in articles if a.content][:5]
    if texts:
        keywords = keyword_extractor.extract_batch(texts, method="tfidf", top_k=5)
        print(f"   ✅ 提取关键词：{', '.join(keywords[:5])}")
    else:
        print("   ⚠️  无内容数据，跳过关键词测试")
    
    return ranking


def test_storage(articles, ranking):
    """测试存储模块"""
    print("\n" + "=" * 60)
    print("💾 测试数据存储模块")
    print("=" * 60)
    
    # 测试 MongoDB
    print("\n🗄️  测试 MongoDB 存储...")
    storage = MongoDBStorage()
    try:
        storage.connect()
        print("   ✅ MongoDB 连接成功")
        
        if articles:
            count = storage.save_articles_batch(articles[:10])
            print(f"   ✅ 保存文章：{count} 篇")
            
            # 测试查询
            recent = storage.get_recent_articles(limit=5)
            print(f"   ✅ 查询最近文章：{len(recent)} 篇")
        
        if ranking:
            for field, items in ranking.items():
                if items:
                    storage.save_hotspot_ranking(field, items)
                    print(f"   ✅ 保存 {field} 热点排行")
        
        storage.close()
        print("   ✅ MongoDB 测试完成")
    except Exception as e:
        print(f"   ❌ MongoDB 测试失败：{e}")
        print("   💡 提示：请确保 MongoDB 服务已启动 (mongodb://localhost:27017)")
    
    # 测试 Redis
    print("\n📦 测试 Redis 缓存...")
    cache = RedisCache()
    try:
        cache.connect()
        print("   ✅ Redis 连接成功")
        
        # 测试热点分数缓存
        if ranking:
            for field, items in ranking.items():
                for item in items[:5]:
                    article = item["article"]
                    score = item["hotspot_score"]
                    cache.set_hotspot_score(field, article.url, score)
                print(f"   ✅ 缓存 {field} 热点分数")
        
        # 测试读取
        if ranking and "military" in ranking:
            top = cache.get_hotspot_ranking("military", 0, 2)
            print(f"   ✅ 读取热点排行：{len(top)} 条")
        
        # 测试统计
        cache.incr_collect_count("test")
        stats = cache.get_stats("test")
        print(f"   ✅ 统计数据：{stats}")
        
        cache.close()
        print("   ✅ Redis 测试完成")
    except Exception as e:
        print(f"   ❌ Redis 测试失败：{e}")
        print("   💡 提示：请确保 Redis 服务已启动 (redis://localhost:6379/0)")


def test_feishu():
    """测试飞书推送"""
    print("\n" + "=" * 60)
    print("📤 测试飞书推送模块")
    print("=" * 60)
    
    pusher = FeishuPusher()
    
    # 检查配置
    if not pusher.app_id or pusher.app_id == "cli_xxx":
        print("\n⚠️  飞书配置未设置，跳过推送测试")
        print("💡 提示：请在 .env 文件中配置 FEISHU_APP_ID 和 FEISHU_APP_SECRET")
        return
    
    try:
        print("\n🔌 测试飞书连接...")
        success = pusher.test_connection()
        if success:
            print("   ✅ 飞书推送测试成功")
        else:
            print("   ❌ 飞书推送失败，请检查配置")
    except Exception as e:
        print(f"   ❌ 测试失败：{e}")


async def main():
    """主测试函数"""
    print("\n" + "🚀" * 30)
    print("   热点分析系统 - 功能测试")
    print("🚀" * 30)
    print(f"\n⏰ 测试时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 1. 测试采集器
    articles = await test_collectors()
    
    # 2. 测试分析引擎
    ranking = test_analyzer(articles)
    
    # 3. 测试存储
    test_storage(articles, ranking)
    
    # 4. 测试飞书推送
    test_feishu()
    
    # 总结
    print("\n" + "=" * 60)
    print("📋 测试总结")
    print("=" * 60)
    print(f"✅ 采集测试：{'通过' if articles else '部分通过'}")
    print(f"✅ 分析测试：{'通过' if ranking else '跳过'}")
    print(f"✅ 存储测试：完成（需确保 MongoDB/Redis 运行）")
    print(f"✅ 推送测试：完成（需配置飞书凭证）")
    print("\n✨ 基本功能测试完成！\n")


if __name__ == "__main__":
    asyncio.run(main())
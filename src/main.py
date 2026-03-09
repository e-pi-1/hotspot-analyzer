"""
Hotspot Analyzer - 主入口
"""
import asyncio
import sys
from loguru import logger

sys.path.append(".")
from config.settings import settings
from collectors import MilitaryCollector, FinanceCollector, AITechCollector
from analyzers import HotspotAnalyzer
from storage import MongoDBStorage, RedisCache
from pusher import FeishuPusher


async def main():
    """主函数 - 执行一次采集分析"""
    # 配置日志
    logger.add(
        settings.LOG_FILE,
        rotation="1 day",
        retention="7 days",
        level=settings.LOG_LEVEL,
    )
    
    logger.info("=" * 50)
    logger.info("Hotspot Analyzer 启动")
    logger.info("=" * 50)
    
    # 初始化存储
    storage = MongoDBStorage()
    cache = RedisCache()
    
    try:
        storage.connect()
        cache.connect()
    except Exception as e:
        logger.error(f"数据库连接失败：{e}")
        return
    
    # 初始化分析器和推送器
    analyzer = HotspotAnalyzer()
    pusher = FeishuPusher()
    
    # 采集数据
    all_articles = []
    collectors = [
        MilitaryCollector(),
        FinanceCollector(),
        AITechCollector(),
    ]
    
    for collector in collectors:
        try:
            logger.info(f"开始采集 {collector.field} 领域数据...")
            articles = await collector.collect(limit=20)
            all_articles.extend(articles)
            logger.info(f"{collector.field} 领域采集完成：{len(articles)} 篇")
        except Exception as e:
            logger.error(f"{collector.name} 采集失败：{e}")
    
    logger.info(f"总采集文章数：{len(all_articles)}")
    
    # 分析热点
    if all_articles:
        logger.info("开始分析热点...")
        ranking = analyzer.get_all_fields_ranking(all_articles, top_n=10)
        
        # 保存结果
        for field, items in ranking.items():
            storage.save_hotspot_ranking(field, items)
            
            # 打印排行
            logger.info(f"\n{field.upper()} TOP5:")
            for i, item in enumerate(items[:5], 1):
                article = item["article"]
                score = item["hotspot_score"]
                logger.info(f"  {i}. {article.title} (热度：{score})")
        
        # 测试推送
        # pusher.send_hotspot_report(ranking)
    
    # 关闭连接
    storage.close()
    cache.close()
    
    logger.info("执行完成")


if __name__ == "__main__":
    asyncio.run(main())

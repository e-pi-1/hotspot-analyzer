"""
定时任务调度器
"""
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from loguru import logger
import sys
import os

# 添加项目根目录到路径
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT_DIR)

from config.settings import settings
from src.collectors import MilitaryCollector, FinanceCollector, AITechCollector, GeneralCollector
from src.analyzers import HotspotAnalyzer
from src.storage import MongoDBStorage, RedisCache
from src.pusher import FeishuPusher


class Scheduler:
    """定时任务调度器"""
    
    def __init__(self):
        self.scheduler = BlockingScheduler()
        self.storage = MongoDBStorage()
        self.cache = RedisCache()
        self.analyzer = HotspotAnalyzer()
        self.pusher = FeishuPusher()
        
        # 初始化连接
        self._init_connections()
    
    def _init_connections(self):
        """初始化数据库连接"""
        try:
            self.storage.connect()
            self.cache.connect()
            logger.info("数据库连接初始化完成")
        except Exception as e:
            logger.error(f"数据库连接失败：{e}")
            raise
    
    def setup_jobs(self):
        """配置定时任务"""
        # 采集任务 - 每 15 分钟执行一次
        self.scheduler.add_job(
            self.collect_and_analyze,
            CronTrigger(minute=f"*/{settings.COLLECT_INTERVAL_MINUTES}"),
            id="collect_job",
            name="采集与分析",
            replace_existing=True,
        )
        
        # 推送任务 - 每天早上 9 点、下午 6 点执行
        self.scheduler.add_job(
            self.send_daily_report,
            CronTrigger(hour="9,18"),
            id="report_job",
            name="每日简报",
            replace_existing=True,
        )
        
        logger.info("定时任务配置完成")
    
    async def collect_and_analyze(self):
        """采集数据并分析"""
        logger.info("开始执行采集任务")
        
        try:
            all_articles = []
            
            # 采集各领域数据
            collectors = [
                MilitaryCollector(),
                FinanceCollector(),
                AITechCollector(),
                GeneralCollector(),
            ]
            
            for collector in collectors:
                try:
                    articles = await collector.collect(limit=settings.MAX_ARTICLES_PER_RUN // 3)
                    all_articles.extend(articles)
                    
                    # 保存到数据库
                    count = self.storage.save_articles_batch(articles)
                    logger.info(f"{collector.field} 领域保存 {count} 篇文章")
                    
                    # 更新缓存
                    self.cache.incr_collect_count(collector.field)
                except Exception as e:
                    logger.error(f"{collector.name} 采集失败：{e}")
            
            # 分析热点
            if all_articles:
                ranking = self.analyzer.get_all_fields_ranking(all_articles, top_n=10)
                
                # 保存热点排行
                for field, items in ranking.items():
                    self.storage.save_hotspot_ranking(field, items)
                    
                    # 更新 Redis 缓存
                    for item in items:
                        article = item["article"]
                        score = item["hotspot_score"]
                        self.cache.set_hotspot_score(field, article.url, score)
                
                logger.info(f"热点分析完成，共处理 {len(all_articles)} 篇文章")
            
        except Exception as e:
            logger.error(f"采集分析任务执行失败：{e}")
    
    def send_daily_report(self):
        """发送每日简报"""
        logger.info("开始发送每日简报")
        
        try:
            # 获取今日热点排行
            ranking_data = {}
            for field in settings.HOTSPOT_FIELDS:
                items = self.cache.get_hotspot_ranking(field, 0, 9)
                ranking_data[field] = items
            
            # 发送飞书消息
            self.pusher.send_hotspot_report(ranking_data)
            
            logger.info("每日简报发送完成")
        except Exception as e:
            logger.error(f"发送每日简报失败：{e}")
    
    def start(self):
        """启动调度器"""
        self.setup_jobs()
        logger.info("调度器启动...")
        
        try:
            self.scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            logger.info("调度器停止")
            self.shutdown()
    
    def shutdown(self):
        """关闭资源"""
        self.storage.close()
        self.cache.close()
        logger.info("资源已释放")


def main():
    """主函数"""
    logger.add(
        settings.LOG_FILE,
        rotation="1 day",
        retention="7 days",
        level=settings.LOG_LEVEL,
    )
    
    scheduler = Scheduler()
    scheduler.start()


if __name__ == "__main__":
    main()
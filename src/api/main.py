"""
FastAPI Web 接口
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import sys
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(ROOT_DIR))

from config.settings import settings
from src.storage import MongoDBStorage, RedisCache
from src.analyzers import HotspotAnalyzer

# 创建 FastAPI 应用
app = FastAPI(
    title="Hotspot Analyzer API",
    description="热点分析系统 API 接口",
    version="0.1.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局变量
storage = None
cache = None
analyzer = None


@app.on_event("startup")
async def startup_event():
    """启动时初始化连接"""
    global storage, cache, analyzer
    storage = MongoDBStorage()
    cache = RedisCache()
    analyzer = HotspotAnalyzer()
    
    try:
        storage.connect()
        cache.connect()
    except Exception as e:
        print(f"警告：数据库连接失败 - {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """关闭时释放资源"""
    global storage, cache
    if storage:
        storage.close()
    if cache:
        cache.close()


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "Hotspot Analyzer API",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/hotspot/{field}")
async def get_hotspot_ranking(
    field: str,
    top_n: int = Query(default=10, ge=1, le=100)
):
    """获取指定领域的热点排行"""
    try:
        items = cache.get_hotspot_ranking(field, 0, top_n - 1, with_scores=True)
        
        result = []
        for url, score in items:
            # 从 MongoDB 获取文章详情
            article = storage.db.articles.find_one({"url": url})
            if article:
                result.append({
                    "url": url,
                    "title": article.get("title"),
                    "source": article.get("source"),
                    "hotspot_score": score,
                    "publish_time": article.get("publish_time"),
                })
        
        return {
            "field": field,
            "count": len(result),
            "updated_at": datetime.now().isoformat(),
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/hotspot/all")
async def get_all_hotspots(top_n: int = Query(default=10, ge=1, le=100)):
    """获取所有领域的热点"""
    result = {}
    for field in settings.HOTSPOT_FIELDS:
        try:
            items = cache.get_hotspot_ranking(field, 0, top_n - 1)
            result[field] = len(items)
        except:
            result[field] = 0
    
    return {
        "fields": result,
        "updated_at": datetime.now().isoformat()
    }


@app.get("/api/articles")
async def get_articles(
    field: Optional[str] = None,
    limit: int = Query(default=20, ge=1, le=100),
    hours: int = Query(default=24, ge=1, le=720)
):
    """获取文章列表"""
    try:
        articles = storage.get_recent_articles(field=field, limit=limit, hours=hours)
        
        return {
            "count": len(articles),
            "field": field,
            "time_range_hours": hours,
            "data": articles
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def get_stats():
    """获取统计数据"""
    try:
        stats = {}
        for field in settings.HOTSPOT_FIELDS:
            stats[field] = cache.get_stats(field)
        
        # 获取总文章数
        total_articles = storage.db.articles.count_documents({})
        
        return {
            "total_articles": total_articles,
            "fields": stats,
            "updated_at": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/search")
async def search_articles(
    keyword: str = Query(..., min_length=1),
    limit: int = Query(default=20, ge=1, le=100)
):
    """搜索文章"""
    try:
        # 使用 MongoDB 文本搜索
        articles = list(storage.db.articles.find(
            {"$text": {"$search": keyword}},
            {"score": {"$meta": "textScore"}}
        ).sort([("score", {"$meta": "textScore"})]).limit(limit))
        
        return {
            "keyword": keyword,
            "count": len(articles),
            "data": articles
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

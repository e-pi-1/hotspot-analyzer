#!/bin/bash

# 启动定时任务调度器
echo "🚀 启动 Hotspot Analyzer 定时任务..."

# 检查依赖服务
echo "📦 检查 MongoDB 和 Redis..."
if ! command -v docker &> /dev/null; then
    echo "⚠️  Docker 未安装，请确保 MongoDB 和 Redis 已启动"
else
    # 使用 Docker Compose 启动依赖
    docker-compose up -d mongodb redis
    echo "✅ MongoDB 和 Redis 已启动"
fi

# 等待服务就绪
echo "⏳ 等待服务就绪..."
sleep 3

# 启动调度器
echo "⏰ 启动定时任务调度器..."
cd "$(dirname "$0")"
python3 src/scheduler/main.py

# 🔥 Hotspot Analyzer - 定时热点分析系统

自动采集、分析多领域热点信息（军事、金融、AI 等），支持定时推送和可视化展示。

## 项目结构

```
hotspot-analyzer/
├── src/
│   ├── collectors/     # 数据采集模块
│   ├── analyzers/      # 热点分析引擎
│   ├── storage/        # 数据存储
│   ├── scheduler/      # 定时任务调度
│   ├── pusher/         # 消息推送（飞书）
│   └── utils/          # 工具函数
├── config/             # 配置文件
├── data/               # 本地数据缓存
├── tests/              # 测试用例
└── docs/               # 文档
```

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 填写必要配置

# 运行采集任务
python src/main.py

# 启动定时任务
python src/scheduler/main.py
```

## 功能特性

- ✅ 多源数据采集（RSS/API/爬虫）
- ✅ 智能热度计算
- ✅ 定时任务调度
- ✅ 飞书消息推送
- ✅ 热点趋势分析

## 技术栈

- Python 3.10+
- FastAPI
- Celery + Redis
- MongoDB
- Playwright

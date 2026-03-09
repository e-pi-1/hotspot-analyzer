# 🚀 快速开始指南

## 1. 环境准备

### 系统要求
- Python 3.10+
- MongoDB 4.4+
- Redis 6.0+

### 安装依赖

```bash
cd hotspot-analyzer
pip install -r requirements.txt
```

### 安装 Playwright（可选，用于动态网页采集）

```bash
playwright install
```

## 2. 配置

### 复制配置文件

```bash
cp .env.example .env
```

### 编辑 .env 文件

```bash
# 飞书配置（从飞书开放平台获取）
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=xxx
FEISHU_CHAT_ID=oc_xxx

# MongoDB 配置（本地或远程）
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB_NAME=hotspot_analyzer

# Redis 配置
REDIS_URL=redis://localhost:6379/0

# 采集配置
COLLECT_INTERVAL_MINUTES=15
MAX_ARTICLES_PER_RUN=100

# 日志配置
LOG_LEVEL=INFO
```

## 3. 启动服务

### 启动 MongoDB

```bash
# macOS (Homebrew)
brew services start mongodb-community

# Ubuntu
sudo systemctl start mongod

# Docker
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

### 启动 Redis

```bash
# macOS (Homebrew)
brew services start redis

# Ubuntu
sudo systemctl start redis

# Docker
docker run -d -p 6379:6379 --name redis redis:latest
```

## 4. 运行测试

### 单次执行采集分析

```bash
python src/main.py
```

### 启动定时任务调度器

```bash
python src/scheduler/main.py
```

### 运行测试用例

```bash
cd tests
pytest test_collector.py -v
```

## 5. 验证飞书推送

编辑 `src/main.py`，取消注释推送代码：

```python
# 取消注释这行
pusher.send_hotspot_report(ranking)
```

然后运行：

```bash
python src/main.py
```

检查飞书是否收到测试消息。

## 6. 自定义采集源

编辑采集器文件添加真实数据源：

### 军事采集器 (`src/collectors/military.py`)

```python
async def _collect_html(self, source: dict) -> List[ArticleData]:
    html = await self.fetch_url(source["url"])
    if not html:
        return []
    
    # 使用 BeautifulSoup 解析
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, 'html.parser')
    
    articles = []
    for item in soup.select('.news-item'):  # 根据实际 HTML 结构调整
        title = item.select_one('.title').text
        url = item.select_one('a')['href']
        # ... 提取其他字段
        
        articles.append(ArticleData(
            title=title,
            url=url,
            source=source["name"],
            field=self.field,
        ))
    
    return articles
```

## 7. 查看日志

日志文件位于 `data/hotspot.log`：

```bash
tail -f data/hotspot.log
```

## 8. 常见问题

### Q: MongoDB 连接失败
A: 检查 MongoDB 是否启动，确认 URI 配置正确

### Q: 飞书推送失败
A: 检查 App ID 和 Secret 是否正确，确认机器人已添加到群聊

### Q: 采集不到数据
A: 检查网站是否有反爬机制，可能需要添加 headers 或使用 Playwright

## 9. 下一步

- [ ] 添加更多数据源
- [ ] 完善热点分析算法
- [ ] 开发 Web Dashboard
- [ ] 添加异常检测和告警
- [ ] 部署到生产环境

---

有问题？查看 [docs/ARCHITECTURE.md](./ARCHITECTURE.md) 了解系统架构详情。

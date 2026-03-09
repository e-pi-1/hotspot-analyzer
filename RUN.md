# 🚀 快速运行指南

## 方式一：使用 Docker（推荐）

### 1. 启动依赖服务

```bash
# 启动 MongoDB 和 Redis
docker-compose up -d
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 填写飞书配置（可选）
```

### 3. 运行测试

```bash
python3 tests/test_full.py
```

### 4. 启动定时任务

```bash
python3 src/scheduler/main.py
```

---

## 方式二：本地运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动 MongoDB

```bash
# macOS
brew services start mongodb-community

# Ubuntu
sudo systemctl start mongod

# Docker
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

### 3. 启动 Redis

```bash
# macOS
brew services start redis

# Ubuntu
sudo systemctl start redis

# Docker
docker run -d -p 6379:6379 --name redis redis:latest
```

### 4. 运行测试

```bash
python3 tests/test_full.py
```

### 5. 启动主程序

```bash
# 单次执行
python3 src/main.py

# 定时任务
python3 src/scheduler/main.py
```

---

## 预期输出

```
🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀
   热点分析系统 - 功能测试
🚀🚀🚀🚀🚀🚀🚀🚀🚀🚀

📥 测试数据采集模块
✅ MilitaryCollector: 5 篇
✅ FinanceCollector: 5 篇
✅ AITechCollector: 10 篇

🧠 测试热点分析模块
📈 热度计算：✅
🏆 领域排行：✅

💾 测试数据存储模块
✅ MongoDB 连接成功
✅ 保存文章：10 篇

📤 测试飞书推送模块
✅ 飞书推送成功

✨ 基本功能测试完成！
```

---

## 查看日志

```bash
tail -f data/hotspot.log
```

---

## 配置飞书推送（可选）

1. 访问 [飞书开放平台](https://open.feishu.cn/)
2. 创建企业自建应用
3. 获取 App ID 和 App Secret
4. 将机器人添加到群聊
5. 编辑 `.env` 文件：

```bash
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=xxx
FEISHU_CHAT_ID=oc_xxx
```

---

## 常见问题

**Q: MongoDB 连接失败**
```bash
# 检查服务是否运行
docker ps | grep mongodb

# 或本地服务
brew services list | grep mongo
```

**Q: 采集不到数据**
- 检查网络连接
- RSS 源可能已变更
- 考虑使用代理或 Playwright

**Q: 飞书推送失败**
- 检查 App ID/Secret 是否正确
- 确认机器人已添加到群聊
- 检查应用权限配置

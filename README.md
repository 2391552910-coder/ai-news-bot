# 🤖 AI News Bot

自动获取每日AI相关新闻并通过邮件推送的程序。

## ✨ 功能特性

- 📰 **多来源爬虫** - 支持机器之心、量子位、TechCrunch AI、Hacker News等多个AI新闻源
- 💾 **SQLite存储** - 轻量级数据库，自动去重
- 📧 **邮件推送** - 每天早上6点自动发送邮件
- 🌐 **Web界面** - 响应式设计，支持搜索和筛选
- ⚙️ **定时任务** - 基于APScheduler的可靠定时调度
- 📊 **数据统计** - 实时查看新闻统计信息

## 🚀 快速开始

### 1. 安装依赖

```bash
cd ai-news-bot
pip install -r requirements.txt
```

### 2. 配置环境

复制配置文件并填写您的邮箱信息：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
# 数据库配置（默认即可）
DATABASE_URL=sqlite:///./ai_news.db

# QQ邮箱SMTP配置
SMTP_HOST=smtp.qq.com
SMTP_PORT=587
SMTP_USER=your_email@qq.com
SMTP_PASSWORD=your_smtp_authorization_code

# 收件人邮箱（多个用逗号分隔）
RECIPIENT_EMAILS=recipient@example.com

# 爬虫和邮件发送时间（默认每天6点）
CRAWL_SCHEDULE=0 6 * * *
EMAIL_SCHEDULE=0 6 * * *
```

**如何获取QQ邮箱SMTP授权码：**
1. 登录 QQ 邮箱网页版
2. 进入 "设置" → "账户"
3. 找到 "POP3/IMAP/SMTP/Exchange/CardDAV/CalDAV服务"
4. 开启 "SMTP服务"
5. 按提示发送短信获取授权码

### 3. 运行程序

```bash
python app/main.py
```

或者使用 uvicorn：

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 4. 访问Web界面

打开浏览器访问：http://localhost:8000

## 📖 使用指南

### Web界面功能

- **新闻列表** - 查看所有AI新闻
- **搜索** - 通过标题或内容搜索新闻
- **筛选** - 按来源筛选新闻
- **统计** - 查看新闻总数、发送状态等
- **删除** - 手动删除不需要的新闻

### API接口

- `GET /api/news` - 获取新闻列表
  - 参数：`page`, `page_size`, `source`
- `GET /api/news/{id}` - 获取单条新闻
- `GET /api/search?q=关键词` - 搜索新闻
- `DELETE /api/news/{id}` - 删除新闻
- `GET /api/stats` - 获取统计数据
- `POST /manual-crawl` - 手动触发爬虫和发送
- `GET /health` - 健康检查

### 手动触发爬虫

如果您想立即爬取新闻并发送，可以调用API：

```bash
curl -X POST http://localhost:8000/manual-crawl
```

## 🔧 高级配置

### 添加新的新闻源

编辑 `app/services/crawler_service.py`，添加新的爬虫方法：

```python
async def crawl_new_source(self) -> List[Dict]:
    # 实现新的爬虫逻辑
    pass
```

并在 `crawl_all()` 方法中添加调用。

### 修改邮件模板

编辑 `app/templates/email_template.html` 来自定义邮件样式。

### 定时任务配置

Cron表达式格式：`分 时 日 月 周`

- `0 6 * * *` - 每天早上6点
- `0 8 * * 1-5` - 工作日早上8点
- `0 9,18 * * *` - 每天早上9点和晚上6点

## 📁 项目结构

```
ai-news-bot/
├── app/
│   ├── __init__.py
│   ├── main.py                 # 应用入口
│   ├── config.py               # 配置管理
│   ├── database.py             # 数据库初始化
│   ├── models/
│   │   └── news.py             # 数据模型
│   ├── services/
│   │   ├── crawler_service.py  # 爬虫服务
│   │   ├── storage_service.py  # 存储服务
│   │   └── email_service.py    # 邮件服务
│   ├── scheduler/
│   │   └── tasks.py            # 定时任务
│   ├── api/
│   │   └── news.py             # API接口
│   └── templates/
│       ├── email_template.html # 邮件模板
│       └── index.html          # Web界面
├── .env                        # 环境配置
├── .env.example                # 配置示例
├── requirements.txt            # 依赖包
├── DESIGN.md                   # 设计文档
└── README.md                   # 使用说明
```

## 🛠️ 维护

### 查看日志

日志文件位于 `logs/app.log`：

```bash
tail -f logs/app.log
```

### 数据库管理

数据库文件：`ai_news.db`

使用 SQLite 命令行查看数据：

```bash
sqlite3 ai_news.db
sqlite> SELECT * FROM news LIMIT 10;
```

### 清理旧数据

程序会自动清理30天前的数据。手动清理：

```python
from app.services.storage_service import StorageService

with StorageService() as storage:
    deleted = storage.cleanup_old_news(days=30)
    print(f"Deleted {deleted} old news items")
```

## ❓ 常见问题

### Q: 爬虫失败怎么办？

检查：
1. 网络连接是否正常
2. 目标网站是否可访问
3. 日志文件中的错误信息
4. 是否被网站封禁（减少爬取频率）

### Q: 邮件发送失败？

检查：
1. SMTP配置是否正确
2. 授权码是否有效
3. 收件人邮箱是否正确
4. 邮箱是否开启SMTP服务

### Q: 如何增加新闻源？

参考 `crawler_service.py` 中的示例，添加新的爬虫方法。

## 📝 开发计划

- [ ] 支持微信小程序推送
- [ ] 添加 Telegram Bot 通知
- [ ] 数据分析和可视化
- [ ] 更多新闻源支持
- [ ] 个性化推荐功能

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

## 👨‍💻 作者

AI News Bot Team

---

**如果对您有帮助，请给个Star ⭐！**

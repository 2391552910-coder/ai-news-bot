# AI News Bot - 项目设计文档

## 1. 项目概述

**项目名称：** ai-news-bot
**项目描述：** 自动获取每日AI相关新闻并通过邮件推送的程序
**目标用户：** AI爱好者、研究人员、从业者

## 2. 技术栈

- **编程语言：** Python 3.x
- **Web框架：** FastAPI
- **数据库：** SQLite
- **爬虫框架：** httpx + BeautifulSoup4
- **邮件服务：** SMTP (QQ邮箱/企业邮箱)
- **定时任务：** APScheduler
- **前端：** HTML5 + CSS3 (响应式设计)

## 3. 核心功能

### 3.1 新闻爬虫
- 多来源支持：
  - 中文：机器之心、量子位、AI科技媒体站
  - 英文：TechCrunch AI、Wired AI、Hacker News
  - RSS订阅聚合
- 智能去重（基于链接）
- 异常处理和重试机制

### 3.2 数据存储
- SQLite轻量级数据库
- 数据模型：标题、链接、来源、摘要、发布时间、标签
- 自动去重
- 支持搜索和筛选

### 3.3 邮件推送
- 定时发送（每天早上6:00）
- HTML格式邮件
- 美观的邮件模板
- 支持多个收件人

### 3.4 Web界面
- 新闻列表展示（分页）
- 搜索功能
- 数据统计
- 响应式设计

## 4. 项目结构

```
ai-news-bot/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI应用入口
│   ├── config.py               # 配置管理
│   ├── database.py             # 数据库连接
│   ├── models/
│   │   ├── __init__.py
│   │   └── news.py             # 新闻数据模型
│   ├── services/
│   │   ├── __init__.py
│   │   ├── crawler_service.py  # 新闻爬虫服务
│   │   ├── storage_service.py  # 数据存储服务
│   │   └── email_service.py    # 邮件发送服务
│   ├── scheduler/
│   │   ├── __init__.py
│   │   └── tasks.py            # 定时任务
│   ├── api/
│   │   ├── __init__.py
│   │   └── news.py             # 新闻API接口
│   ├── templates/
│   │   └── email_template.html # HTML邮件模板
│   └── static/
│       └── css/
│           └── style.css       # Web界面样式
├── .env                        # 环境配置
├── requirements.txt            # 依赖包
└── README.md                   # 使用说明
```

## 5. 数据库设计

### 5.1 News 表
- `id`: INTEGER PRIMARY KEY
- `title`: VARCHAR(500) - 新闻标题
- `url`: VARCHAR(1000) UNIQUE - 新闻链接
- `source`: VARCHAR(100) - 来源网站
- `summary`: TEXT - 新闻摘要
- `published_at`: DATETIME - 发布时间
- `created_at`: DATETIME - 记录创建时间
- `is_sent`: BOOLEAN - 是否已发送邮件
- `tags`: VARCHAR(200) - 标签（AI相关）

## 6. API接口设计

### 6.1 新闻管理
- `GET /api/news` - 获取新闻列表（支持分页、筛选）
- `GET /api/news/{id}` - 获取单条新闻详情
- `GET /api/news/search?q=关键词` - 搜索新闻
- `DELETE /api/news/{id}` - 删除新闻

### 6.2 配置管理
- `GET /api/config` - 获取配置信息
- `PUT /api/config` - 更新配置

### 6.3 统计信息
- `GET /api/stats` - 获取统计数据

## 7. 邮件模板设计

### 7.1 邮件内容
- 每日新闻摘要
- 新闻标题和链接
- 来源网站
- 发布时间
- 美观的HTML样式

### 7.2 发送频率
- 每天早上6:00自动发送
- 可配置发送时间

## 8. 配置项

- `DATABASE_URL`: SQLite数据库路径
- `SMTP_HOST`: SMTP服务器地址
- `SMTP_PORT`: SMTP端口
- `SMTP_USER`: 发送邮箱
- `SMTP_PASSWORD`: 邮箱密码
- `RECIPIENT_EMAILS`: 收件人邮箱（逗号分隔）
- `CRAWL_SCHEDULE`: 爬虫执行时间
- `EMAIL_SCHEDULE`: 邮件发送时间

## 9. 部署方式

### 9.1 本地运行
```bash
cd ai-news-bot
pip install -r requirements.txt
python app/main.py
```

### 9.2 后台运行
使用nohup或systemd保持运行

## 10. 错误处理

- 爬虫失败：记录日志，重试3次
- 邮件发送失败：记录日志，发送告警
- 数据库错误：异常捕获，事务回滚

## 11. 日志记录

- 使用Python logging模块
- 日志级别：DEBUG, INFO, WARNING, ERROR
- 日志输出：控制台 + 文件
- 日志文件：logs/app.log

## 12. 安全考虑

- 敏感信息存储在.env文件
- 邮箱密码使用环境变量
- API接口添加基本认证（可选）
- 防止爬虫被封禁：添加User-Agent，随机延时

## 13. 性能优化

- 数据库连接池
- 爬虫并发控制
- 缓存机制（可选）
- 分页查询

## 14. 未来扩展

- 微信小程序推送
- Telegram Bot通知
- 数据分析和可视化
- 更多新闻来源
- 个性化推荐

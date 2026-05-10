# 🚀 AI News Bot - 快速使用指南

## 📋 立即开始

### 第一步：安装依赖

```bash
cd c:\Users\Admin\Desktop\5.9\ai-news-bot
pip install -r requirements.txt
```

### 第二步：配置邮箱

打开 `.env` 文件，填写以下信息：

```env
# QQ邮箱SMTP配置
SMTP_HOST=smtp.qq.com
SMTP_PORT=587
SMTP_USER=your_email@qq.com        # 改成你的QQ邮箱
SMTP_PASSWORD=your授权码            # 填入SMTP授权码

# 收件人邮箱（多个用逗号分隔）
RECIPIENT_EMAILS=your_email@example.com  # 改成你的邮箱
```

**获取QQ邮箱SMTP授权码：**
1. 登录 QQ 邮箱网页版
2. Settings → 账户
3. POP3/IMAP/SMTP/Exchange/CardDAV/CalDAV服务
4. 开启 SMTP 服务
5. 发送短信获取授权码

### 第三步：运行测试

```bash
python test.py
```

### 第四步：启动程序

```bash
python run.py
```

### 第五步：访问Web界面

打开浏览器访问：
- 🌐 Web界面：http://localhost:8000/api/
- 📚 API文档：http://localhost:8000/docs
- ❤️ 健康检查：http://localhost:8000/health

## ⚡ 快速命令

### 手动触发爬虫和发送

```bash
curl -X POST http://localhost:8000/manual-crawl
```

### 查看API文档

访问：http://localhost:8000/docs

## 🎯 核心功能

✅ **自动爬取** - 每天早上6点自动爬取AI新闻
✅ **邮件推送** - 自动发送HTML格式精美邮件
✅ **Web管理** - 查看、搜索、删除新闻
✅ **数据统计** - 实时查看新闻统计

## 📊 Web界面功能

1. **仪表盘** - 查看总新闻数、今日新增等统计
2. **搜索** - 通过标题或内容搜索新闻
3. **筛选** - 按来源筛选新闻
4. **管理** - 删除不需要的新闻

## 🔧 常用配置

### 修改爬虫时间

编辑 `.env`：

```env
CRAWL_SCHEDULE=0 8 * * *  # 改成早上8点
```

### 修改新闻数量

```env
NEWS_LIMIT_PER_DAY=30  # 每天最多发送30条新闻
```

### 查看日志

```bash
type logs\app.log
```

## 🐛 故障排除

### 问题：无法连接数据库

```bash
del ai_news.db
python test.py
```

### 问题：邮件发送失败

检查：
1. SMTP配置是否正确
2. 授权码是否有效
3. 收件人邮箱是否正确

### 问题：爬虫失败

检查网络连接和网站是否可访问。

## 📞 获取帮助

- 📖 查看 README.md 完整文档
- 📚 访问 http://localhost:8000/docs 查看API文档
- 🐛 查看 logs/app.log 日志文件

---

**🎉 恭喜！您的AI新闻机器人已准备就绪！**

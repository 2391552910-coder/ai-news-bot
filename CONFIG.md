# AI News Bot - 配置说明

## 📝 配置文件

项目使用 `.env` 文件进行配置，首次运行前请先配置以下必填项：

### 必填配置

```env
# 1. SMTP邮箱配置（用于发送邮件）
SMTP_HOST=smtp.qq.com
SMTP_PORT=587
SMTP_USER=your_email@qq.com
SMTP_PASSWORD=your_smtp_auth_code

# 2. 收件人邮箱
RECIPIENT_EMAILS=recipient@example.com
```

### 可选配置

```env
# 数据库配置（默认即可）
DATABASE_URL=sqlite:///./ai_news.db

# 爬虫和邮件发送时间（默认每天早上6点）
CRAWL_SCHEDULE=0 6 * * *
EMAIL_SCHEDULE=0 6 * * *

# 新闻数量限制
NEWS_LIMIT_PER_DAY=20

# 请求超时时间（秒）
REQUEST_TIMEOUT=30

# 最大重试次数
MAX_RETRIES=3

# 日志级别
LOG_LEVEL=INFO
```

## 🔐 安全提醒

⚠️ **重要：**
1. `.env` 文件包含敏感信息，不要提交到Git
2. SMTP密码使用授权码，不是邮箱登录密码
3. 定期检查和更新配置

## 📋 配置检查清单

- [ ] SMTP_HOST 配置正确
- [ ] SMTP_USER 配置为您的QQ邮箱
- [ ] SMTP_PASSWORD 配置为16位授权码
- [ ] RECIPIENT_EMAILS 配置收件人邮箱
- [ ] 数据库目录有写入权限

## 🐛 配置问题排查

### 问题：邮件发送失败

**可能原因：**
1. SMTP授权码无效 → 重新获取授权码
2. SMTP配置错误 → 检查host和port
3. 收件人邮箱格式错误 → 确保邮箱格式正确

**解决方案：**
```bash
# 测试SMTP连接
python -c "import smtplib; s=smtplib.SMTP('smtp.qq.com', 587); s.starttls(); s.login('your_email@qq.com', 'your_auth_code')"
```

### 问题：数据库连接失败

**可能原因：**
1. 数据库文件权限不足
2. 数据库文件损坏

**解决方案：**
```bash
# 删除旧数据库重新创建
del ai_news.db
python test.py
```

## 🔧 高级配置

### 使用Gmail发送邮件

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

### 使用企业邮箱

```env
SMTP_HOST=smtp.exmail.qq.com
SMTP_PORT=465
SMTP_USER=your_email@company.com
SMTP_PASSWORD=your_password
```

### 修改发送时间

```env
# 每天早上8点
CRAWL_SCHEDULE=0 8 * * *
EMAIL_SCHEDULE=0 8 * * *

# 工作日早上9点
CRAWL_SCHEDULE=0 9 * * 1-5
EMAIL_SCHEDULE=0 9 * * 1-5

# 每12小时一次
CRAWL_SCHEDULE=0 6,18 * * *
EMAIL_SCHEDULE=0 6,18 * * *
```

## 📊 配置验证

运行测试脚本验证配置：

```bash
python test.py
```

所有测试通过后即可正常使用。

## 📞 获取帮助

- 查看 README.md 完整文档
- 查看 QUICK_START.md 快速入门
- 查看 DESIGN.md 设计文档
- 查看 logs/app.log 日志文件
- 访问 http://localhost:8000/docs 查看API文档

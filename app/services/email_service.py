import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import List
import logging
from datetime import datetime
from jinja2 import Template
from app.config import settings
from app.models.news import News
from app.services.summary_service import SummaryService

logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self):
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.smtp_user = settings.smtp_user
        self.smtp_password = settings.smtp_password

    def _load_email_template(self) -> str:
        try:
            with open("app/templates/email_template.html", "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            logger.warning("Email template not found, using default template")
            return self._get_default_template()

    def _get_default_template(self) -> str:
        return """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 800px; margin: 0 auto; padding: 20px; }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }
        .header h1 { margin: 0; font-size: 28px; }
        .header p { margin: 10px 0 0 0; opacity: 0.9; }
        .summary-block { background: #fff8e1; border-left: 4px solid #f9a825; padding: 20px 25px; margin: 0; }
        .summary-block h2 { margin: 0 0 10px 0; font-size: 16px; color: #f57f17; }
        .summary-block p { margin: 0; color: #555; line-height: 1.7; white-space: pre-wrap; }
        .content { background: #f9f9f9; padding: 30px; }
        .news-item { background: white; padding: 20px; margin-bottom: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .news-title { color: #667eea; font-size: 18px; font-weight: bold; margin-bottom: 10px; }
        .news-title a { color: #667eea; text-decoration: none; }
        .news-title a:hover { text-decoration: underline; }
        .news-meta { font-size: 12px; color: #999; margin-bottom: 10px; }
        .news-summary { color: #555; line-height: 1.5; }
        .footer { background: #333; color: white; padding: 20px; text-align: center; border-radius: 0 0 10px 10px; font-size: 12px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>AI 每日新闻</h1>
        <p>{{ date }}</p>
    </div>
    {% if overall_summary %}
    <div class="summary-block">
        <h2>今日要点总结</h2>
        <p>{{ overall_summary }}</p>
    </div>
    {% endif %}
    <div class="content">
        {% for news in news_list %}
        <div class="news-item">
            <div class="news-title">
                <a href="{{ news.url }}" target="_blank">{{ news.title }}</a>
            </div>
            <div class="news-meta">{{ news.source }} | {{ news.published_at }}</div>
            <div class="news-summary">{{ news.summary }}</div>
        </div>
        {% endfor %}
    </div>
    <div class="footer">
        <p>AI News Bot - 每日自动更新</p>
        <p>退订请联系管理员</p>
    </div>
</body>
</html>
"""

    def _render_email_content(self, news_list: List[News], summaries: list = None) -> str:
        template_str = self._load_email_template()
        template = Template(template_str)

        news_data = []
        for news in news_list:
            news_data.append({
                "title": news.title,
                "url": news.url,
                "source": news.source,
                "summary": news.summary or "",
                "published_at": news.published_at.strftime("%Y-%m-%d %H:%M") if news.published_at else "未知"
            })

        return template.render(
            news_list=news_data,
            summaries=summaries or [],
            date=datetime.now().strftime("%Y年%m月%d日")
        )

    def send_email(self, news_list: List[News], subject: str = None) -> bool:
        if not news_list:
            logger.warning("No news to send")
            return False

        recipients = settings.get_recipient_list()
        if not recipients:
            logger.error("No recipients configured")
            return False

        if not self.smtp_user or not self.smtp_password:
            logger.error("SMTP credentials not configured")
            return False

        try:
            # 先用 LLM 对每条新闻生成一句话总结
            summaries = []
            if settings.openai_api_key:
                logger.info("Generating per-news summaries via LLM...")
                summary_service = SummaryService()
                summaries = summary_service.summarize_news_list(news_list)

            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject or f"AI 每日新闻 - {datetime.now().strftime('%Y年%m月%d日')}"
            msg["From"] = self.smtp_user
            msg["To"] = ", ".join(recipients)

            html_content = self._render_email_content(news_list, summaries)
            msg.attach(MIMEText(html_content, "html", "utf-8"))

            logger.info(f"Sending email to {len(recipients)} recipients...")
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.sendmail(self.smtp_user, recipients, msg.as_string())

            logger.info(f"Email sent successfully to {len(recipients)} recipients")
            return True

        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False

    def send_daily_newsletter(self) -> bool:
        from app.services.storage_service import StorageService

        with StorageService() as storage:
            news_list = storage.get_unsent_news(limit=settings.news_limit_per_day)

            if not news_list:
                logger.info("No new news to send today")
                return False

            success = self.send_email(news_list)

            if success:
                news_ids = [news.id for news in news_list]
                storage.mark_as_sent(news_ids)
                logger.info(f"Marked {len(news_ids)} news as sent")

            return success

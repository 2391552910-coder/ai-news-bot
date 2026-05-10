import logging
from datetime import datetime
from app.services.aihot_service import AihotService
from app.services.storage_service import StorageService
from app.services.email_service import EmailService
from app.config import settings
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)


def fetch_and_send_news():
    logger.info("=" * 60)
    logger.info(f"Starting news fetch at {datetime.now()}")
    logger.info("=" * 60)

    try:
        with AihotService() as aihot:
            news_items = aihot.fetch_selected(take=15)

        if not news_items:
            logger.warning("No news items fetched from aihot")
            return

        with StorageService() as storage:
            saved_count = storage.save_batch_news(news_items)
            logger.info(f"Saved {saved_count} new news items")

        logger.info("=" * 60)
        logger.info(f"Starting email newsletter at {datetime.now()}")
        logger.info("=" * 60)

        email_service = EmailService()
        success = email_service.send_daily_newsletter()

        if success:
            logger.info("Email newsletter sent successfully")
        else:
            logger.warning("No email sent (no unsent news or send failed)")

    except Exception as e:
        logger.error(f"Error during fetch and send: {e}", exc_info=True)


def start_scheduler():
    scheduler = AsyncIOScheduler()

    scheduler.add_job(
        fetch_and_send_news,
        trigger=CronTrigger(hour=6, minute=0),
        id="daily_news_fetch",
        name="每日AI新闻获取和推送",
        replace_existing=True,
    )

    logger.info("Scheduler started successfully")
    logger.info("Daily fetch scheduled at 06:00")

    scheduler.start()
    return scheduler

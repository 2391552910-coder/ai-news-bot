import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from app.api import news_router
from app.scheduler import start_scheduler
from app.models.news import init_db
from app.config import settings

logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/app.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)

scheduler = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global scheduler
    logger.info("Starting AI News Bot...")

    init_db()
    logger.info("Database initialized")

    scheduler = start_scheduler()
    logger.info("Scheduler started")

    yield

    if scheduler:
        scheduler.shutdown()
        logger.info("Scheduler stopped")


app = FastAPI(
    title="AI News Bot",
    description="自动获取每日AI相关新闻并通过邮件推送",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(news_router)


@app.get("/", tags=["Root"])
async def root():
    return RedirectResponse(url="/api/")


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "ok",
        "version": "1.0.0",
        "service": "AI News Bot"
    }


@app.post("/manual-send", tags=["Manual"])
async def manual_send():
    from app.scheduler.tasks import fetch_and_send_news
    try:
        fetch_and_send_news()
        return {"message": "Manual fetch and send completed"}
    except Exception as e:
        logger.error(f"Manual send failed: {e}")
        return {"message": f"Manual send failed: {str(e)}"}, 500


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import logging
from app.models.news import News, SessionLocal

logger = logging.getLogger(__name__)


class StorageService:
    def __init__(self):
        self.db = SessionLocal()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.db.close()

    def save_news(self, news_data: Dict) -> Optional[News]:
        try:
            existing = self.db.query(News).filter(News.url == news_data["url"]).first()
            if existing:
                logger.info(f"News already exists: {news_data['title']}")
                return None

            news = News(**news_data)
            self.db.add(news)
            self.db.commit()
            self.db.refresh(news)
            logger.info(f"Saved news: {news_data['title']}")
            return news
        except IntegrityError as e:
            self.db.rollback()
            logger.warning(f"Duplicate news: {e}")
            return None
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error saving news: {e}")
            return None

    def save_batch_news(self, news_list: List[Dict]) -> int:
        saved_count = 0
        for news_data in news_list:
            if self.save_news(news_data):
                saved_count += 1
        return saved_count

    def get_news_list(self, skip: int = 0, limit: int = 20,
                     source: Optional[str] = None,
                     start_date: Optional[datetime] = None,
                     end_date: Optional[datetime] = None) -> List[News]:
        query = self.db.query(News)

        if source:
            query = query.filter(News.source == source)

        if start_date:
            query = query.filter(News.published_at >= start_date)

        if end_date:
            query = query.filter(News.published_at <= end_date)

        return query.order_by(News.published_at.desc()).offset(skip).limit(limit).all()

    def get_news_by_id(self, news_id: int) -> Optional[News]:
        return self.db.query(News).filter(News.id == news_id).first()

    def search_news(self, keyword: str, skip: int = 0, limit: int = 20) -> List[News]:
        return self.db.query(News).filter(
            (News.title.contains(keyword)) | (News.summary.contains(keyword))
        ).order_by(News.published_at.desc()).offset(skip).limit(limit).all()

    def delete_news(self, news_id: int) -> bool:
        news = self.get_news_by_id(news_id)
        if news:
            self.db.delete(news)
            self.db.commit()
            logger.info(f"Deleted news: {news_id}")
            return True
        return False

    def get_unsent_news(self, limit: int = 20) -> List[News]:
        return self.db.query(News).filter(
            News.is_sent == False
        ).order_by(News.published_at.desc()).limit(limit).all()

    def mark_as_sent(self, news_ids: List[int]) -> int:
        count = self.db.query(News).filter(
            News.id.in_(news_ids)
        ).update({News.is_sent: True}, synchronize_session=False)

        self.db.commit()
        return count

    def get_statistics(self) -> Dict:
        total = self.db.query(News).count()
        sent = self.db.query(News).filter(News.is_sent == True).count()

        sources = self.db.query(News.source, func.count(News.id).label("count")).group_by(News.source).all()

        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_count = self.db.query(News).filter(News.created_at >= today).count()

        return {
            "total": total,
            "sent": sent,
            "unsent": total - sent,
            "today": today_count,
            "sources": [{"source": s[0], "count": s[1]} for s in sources]
        }

    def get_all_sources(self) -> List[str]:
        sources = self.db.query(News.source).distinct().all()
        return [s[0] for s in sources]

    def cleanup_old_news(self, days: int = 30) -> int:
        cutoff_date = datetime.now() - timedelta(days=days)
        deleted = self.db.query(News).filter(News.created_at < cutoff_date).delete()
        self.db.commit()
        logger.info(f"Cleaned up {deleted} old news items")
        return deleted

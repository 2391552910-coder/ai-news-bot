from fastapi import APIRouter, Query, HTTPException
from fastapi.responses import HTMLResponse
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from app.services.storage_service import StorageService
from app.models.news import News

router = APIRouter(prefix="/api", tags=["News"])


class NewsResponse(BaseModel):
    id: int
    title: str
    url: str
    source: str
    summary: Optional[str]
    published_at: Optional[str]
    created_at: Optional[str]
    is_sent: bool
    tags: Optional[str]


class NewsListResponse(BaseModel):
    items: List[NewsResponse]
    total: int
    page: int
    page_size: int


class StatisticsResponse(BaseModel):
    total: int
    sent: int
    unsent: int
    today: int
    sources: List[dict]


@router.get("/", response_class=HTMLResponse)
async def home():
    with open("app/templates/index.html", "r", encoding="utf-8") as f:
        return f.read()


@router.get("/news", response_model=NewsListResponse)
async def get_news(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    source: Optional[str] = None,
    keyword: Optional[str] = None
):
    skip = (page - 1) * page_size

    with StorageService() as storage:
        if keyword:
            items = storage.search_news(keyword, skip=skip, limit=page_size)
            total = len(items)
        else:
            items = storage.get_news_list(skip=skip, limit=page_size, source=source)
            stats = storage.get_statistics()
            total = stats["total"]

        return NewsListResponse(
            items=[NewsResponse(**item.to_dict()) for item in items],
            total=total,
            page=page,
            page_size=page_size
        )


@router.get("/news/{news_id}", response_model=NewsResponse)
async def get_news_detail(news_id: int):
    with StorageService() as storage:
        news = storage.get_news_by_id(news_id)
        if not news:
            raise HTTPException(status_code=404, detail="News not found")
        return NewsResponse(**news.to_dict())


@router.delete("/news/{news_id}")
async def delete_news(news_id: int):
    with StorageService() as storage:
        success = storage.delete_news(news_id)
        if not success:
            raise HTTPException(status_code=404, detail="News not found")
        return {"message": "News deleted successfully"}


@router.get("/search")
async def search_news(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100)
):
    skip = (page - 1) * page_size

    with StorageService() as storage:
        items = storage.search_news(q, skip=skip, limit=page_size)
        return NewsListResponse(
            items=[NewsResponse(**item.to_dict()) for item in items],
            total=len(items),
            page=page,
            page_size=page_size
        )


@router.get("/stats", response_model=StatisticsResponse)
async def get_statistics():
    with StorageService() as storage:
        stats = storage.get_statistics()
        return StatisticsResponse(**stats)


@router.get("/sources")
async def get_sources():
    with StorageService() as storage:
        sources = storage.get_all_sources()
        return {"sources": sources}

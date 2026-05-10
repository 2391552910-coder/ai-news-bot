import httpx
import logging
from datetime import datetime, timezone
from typing import List, Dict

logger = logging.getLogger(__name__)

AIHOT_BASE = "https://aihot.virxact.com"
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)


class AihotService:
    def __init__(self):
        self.client = httpx.Client(
            headers={"User-Agent": UA},
            timeout=30,
            follow_redirects=True,
        )

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.client.close()

    def fetch_selected(self, take: int = 15) -> List[Dict]:
        """拉取最新精选条目，返回标准化新闻字典列表。"""
        url = f"{AIHOT_BASE}/api/public/items"
        params = {"mode": "selected", "take": take}

        try:
            resp = self.client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            logger.error(f"Failed to fetch aihot items: {e}")
            return []

        items = data.get("items", [])
        logger.info(f"Fetched {len(items)} items from aihot")

        result = []
        for item in items:
            published_at = None
            raw_ts = item.get("publishedAt")
            if raw_ts:
                try:
                    published_at = datetime.fromisoformat(
                        raw_ts.replace("Z", "+00:00")
                    ).replace(tzinfo=None)
                except Exception:
                    published_at = datetime.utcnow()

            result.append({
                "title": (item.get("title") or item.get("title_en") or "").strip(),
                "url": (item.get("url") or "").strip(),
                "source": (item.get("source") or "AI HOT").strip(),
                "summary": (item.get("summary") or "").strip(),
                "published_at": published_at or datetime.utcnow(),
                "tags": item.get("category") or "AI",
            })

        return result

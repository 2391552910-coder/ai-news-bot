import httpx
from bs4 import BeautifulSoup
from typing import List, Dict
from datetime import datetime
import asyncio
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class CrawlerService:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        self.timeout = settings.request_timeout
        self.max_retries = settings.max_retries

    async def fetch_page(self, url: str) -> str:
        async with httpx.AsyncClient(timeout=self.timeout, headers=self.headers, follow_redirects=True) as client:
            for attempt in range(self.max_retries):
                try:
                    response = await client.get(url)
                    response.raise_for_status()
                    return response.text
                except Exception as e:
                    logger.warning(f"Failed to fetch {url} (attempt {attempt + 1}/{self.max_retries}): {e}")
                    if attempt < self.max_retries - 1:
                        await asyncio.sleep(2 ** attempt)
                    else:
                        raise

    def parse_news_item(self, item: Dict) -> Dict:
        return {
            "title": item.get("title", "").strip(),
            "url": item.get("url", "").strip(),
            "source": item.get("source", "").strip(),
            "summary": item.get("summary", "").strip(),
            "published_at": item.get("published_at", datetime.now()),
            "tags": "AI"
        }

    async def crawl_jiqizhixin(self) -> List[Dict]:
        logger.info("Crawling 机器之心...")
        news_items = []
        try:
            url = "https://www.jiqizhixin.com"
            html = await self.fetch_page(url)
            soup = BeautifulSoup(html, "html.parser")

            articles = soup.find_all("article", class_="article-item")[:10]
            for article in articles:
                title_elem = article.find("h3") or article.find("a", class_="title")
                link_elem = article.find("a")
                summary_elem = article.find("p", class_="description")

                if title_elem and link_elem:
                    news_items.append(self.parse_news_item({
                        "title": title_elem.get_text(),
                        "url": link_elem.get("href", ""),
                        "source": "机器之心",
                        "summary": summary_elem.get_text() if summary_elem else ""
                    }))
        except Exception as e:
            logger.error(f"Error crawling 机器之心: {e}")

        return news_items

    async def crawl_liangziwei(self) -> List[Dict]:
        logger.info("Crawling 量子位...")
        news_items = []
        try:
            url = "https://www.qbitai.com"
            html = await self.fetch_page(url)
            soup = BeautifulSoup(html, "html.parser")

            articles = soup.find_all("div", class_="news-item")[:10]
            for article in articles:
                title_elem = article.find("h3") or article.find("a", class_="title")
                link_elem = article.find("a")
                summary_elem = article.find("p", class_="desc")

                if title_elem and link_elem:
                    news_items.append(self.parse_news_item({
                        "title": title_elem.get_text(),
                        "url": link_elem.get("href", ""),
                        "source": "量子位",
                        "summary": summary_elem.get_text() if summary_elem else ""
                    }))
        except Exception as e:
            logger.error(f"Error crawling 量子位: {e}")

        return news_items

    async def crawl_techcrunch_ai(self) -> List[Dict]:
        logger.info("Crawling TechCrunch AI...")
        news_items = []
        try:
            url = "https://techcrunch.com/category/artificial-intelligence/"
            html = await self.fetch_page(url)
            soup = BeautifulSoup(html, "html.parser")

            articles = soup.find_all("div", class_="post-block")[:10]
            for article in articles:
                title_elem = article.find("h2", class_="post-block__title")
                link_elem = article.find("a", class_="post-block__title-link")
                summary_elem = article.find("p", class_="post-block__excerpt")

                if title_elem and link_elem:
                    news_items.append(self.parse_news_item({
                        "title": title_elem.get_text(),
                        "url": link_elem.get("href", ""),
                        "source": "TechCrunch AI",
                        "summary": summary_elem.get_text() if summary_elem else ""
                    }))
        except Exception as e:
            logger.error(f"Error crawling TechCrunch AI: {e}")

        return news_items

    async def crawl_hackernews(self) -> List[Dict]:
        logger.info("Crawling Hacker News...")
        news_items = []
        try:
            url = "https://news.ycombinator.com"
            html = await self.fetch_page(url)
            soup = BeautifulSoup(html, "html.parser")

            articles = soup.find_all("tr", class_="athing")[:15]
            for article in articles:
                title_elem = article.find("span", class_="titleline")
                link_elem = title_elem.find("a") if title_elem else None

                if link_elem:
                    subtext = article.find_next("td", class_="subtext")
                    age_elem = subtext.find("span", class_="age") if subtext else None

                    news_items.append(self.parse_news_item({
                        "title": link_elem.get_text(),
                        "url": link_elem.get("href", ""),
                        "source": "Hacker News",
                        "summary": f"Points: {subtext.find('span', class_='score').get_text() if subtext else ''}"
                    }))
        except Exception as e:
            logger.error(f"Error crawling Hacker News: {e}")

        return news_items

    async def crawl_all(self) -> List[Dict]:
        logger.info("Starting to crawl all sources...")

        tasks = [
            self.crawl_jiqizhixin(),
            self.crawl_liangziwei(),
            self.crawl_techcrunch_ai(),
            self.crawl_hackernews()
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        all_news = []
        for result in results:
            if isinstance(result, list):
                all_news.extend(result)
            elif isinstance(result, Exception):
                logger.error(f"Crawler task failed: {result}")

        logger.info(f"Crawled {len(all_news)} news items from all sources")

        return all_news

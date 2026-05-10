import json
import logging
from typing import List, Dict
from openai import OpenAI
from app.config import settings
from app.models.news import News

logger = logging.getLogger(__name__)


class SummaryService:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
        self.model = settings.openai_model

    def summarize_news_list(self, news_list: List[News]) -> List[Dict]:
        """从新闻列表中挑选5条最重要的，每条生成约50字中文总结。

        每个元素：{"index": int, "title": str, "url": str, "source": str, "summary": str}
        """
        if not news_list:
            return []

        news_text = ""
        for i, news in enumerate(news_list, 1):
            news_text += f"{i}. 标题：{news.title}\n"
            news_text += f"   来源：{news.source}\n"
            if news.summary:
                news_text += f"   原摘要：{news.summary}\n"
            news_text += "\n"

        prompt = (
            "以下是今日收集到的新闻列表，请从中挑选5条最重要、最有价值的新闻，"
            "每条用中文写一句话总结，字数控制在50字左右，语言简洁、信息密度高。\n\n"
            "严格按照以下 JSON 格式返回，不要输出任何其他内容，index 填写你选中的原始编号：\n"
            '[{"index": 原始编号, "summary": "..."}, ...]\n\n'
            "新闻列表：\n\n"
            + news_text
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=600,
            )
            raw = response.choices[0].message.content.strip()

            start = raw.find("[")
            end = raw.rfind("]") + 1
            parsed = json.loads(raw[start:end])

            # 按原始编号映射回新闻数据
            index_map = {item["index"]: item["summary"] for item in parsed}
            result = []
            seq = 1
            for item in parsed:
                orig_idx = item["index"]
                news = news_list[orig_idx - 1]
                result.append({
                    "index": seq,
                    "title": news.title,
                    "url": news.url,
                    "source": news.source,
                    "summary": index_map.get(orig_idx, ""),
                })
                seq += 1

            logger.info(f"Generated {len(result)} top summaries")
            return result

        except Exception as e:
            logger.error(f"Failed to generate summaries: {e}")
            return [
                {
                    "index": i,
                    "title": news.title,
                    "url": news.url,
                    "source": news.source,
                    "summary": news.summary or "",
                }
                for i, news in enumerate(news_list[:5], 1)
            ]

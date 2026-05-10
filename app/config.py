from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    database_url: str = "sqlite:///./ai_news.db"
    smtp_host: str = "smtp.qq.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    recipient_emails: str = ""
    crawl_schedule: str = "0 6 * * *"
    email_schedule: str = "0 6 * * *"
    news_limit_per_day: int = 20
    request_timeout: int = 30
    max_retries: int = 3
    log_level: str = "INFO"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com"
    openai_model: str = "gpt-4o"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    def get_recipient_list(self) -> List[str]:
        if not self.recipient_emails:
            return []
        return [email.strip() for email in self.recipient_emails.split(",")]


settings = Settings()

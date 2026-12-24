"""应用配置。MVP 默认 SQLite 零配置启动，生产通过环境变量切换到 PostgreSQL。"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "DataGov"
    api_prefix: str = "/api/v1"

    # MVP 默认 SQLite，无需额外安装数据库即可运行；
    # 生产设置 DATABASE_URL=postgresql+psycopg2://user:pass@host/db
    database_url: str = "sqlite:///./datagov.db"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

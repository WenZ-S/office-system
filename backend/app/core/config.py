# 运行配置入口：集中管理数据库连接、JWT 密钥等可变参数。
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "mysql+pymysql://root:123456@127.0.0.1:3306/office?charset=utf8mb4"
    secret_key: str = "please-change-this-secret-key"
    access_token_expire_minutes: int = 1440
    algorithm: str = "HS256"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()

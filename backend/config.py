from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DB_URL: str
    ANTHROPIC_API_KEY: str

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Steam
    steam_publisher_key: str
    steam_app_id: int
    steam_identity: str = "game_backend"

    # App
    app_env: str = "development"
    secret_key: str
    debug: bool = False
    db_url: str
    jwt_algorithm: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


settings = Settings()

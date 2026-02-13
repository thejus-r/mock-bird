from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DB_URI: str = "mongodb://root:example@localhost:27017"
    DB_NAME: str = "mockbird-db"
    SECRET_KEY: str = "supersecretkey"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672"

    class Config:
        config = ".env"


settings = Settings()  # type: ignore

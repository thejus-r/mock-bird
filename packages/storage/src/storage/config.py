from pydantic_settings import BaseSettings, SettingsConfigDict


class StorageSetting(BaseSettings):
    endpoint_url: str = "http://localhost:9000"
    access_key: str = "minioadmin"
    secret_key: str = "minioadmin"
    bucket_name: str = "mockbird"
    region: str = "auto"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


storageSettings = StorageSetting()

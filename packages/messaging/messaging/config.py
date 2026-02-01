from pydantic_settings import BaseSettings


class RabbitMQSettings(BaseSettings):
    url: str = "amqp://guest:guest@localhost:5672"
    pool_size: int = 2


def get_rabbitmq_settings() -> RabbitMQSettings:
    return RabbitMQSettings()

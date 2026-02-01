import json
import logging
from typing import Awaitable, Callable, Optional, Type, TypeVar

import aio_pika
from aio_pika.abc import AbstractChannel, AbstractConnection, AbstractIncomingMessage
from pydantic import BaseModel

from messaging.config import RabbitMQSettings

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class AsyncMQ:
    def __init__(self, settings: RabbitMQSettings):
        self._url = settings.url
        self._connection: Optional[AbstractConnection] = None
        self._channel: Optional[AbstractChannel] = None

    async def connect(self):
        if self._connection and not self._connection.is_closed:
            return

        try:
            self._connection = await aio_pika.connect_robust(self._url)
            self._channel = await self._connection.channel()
            logger.info("connected to RabbitMQ")
        except Exception as e:
            logger.error(f"failed to connect to RabbitMQ: {e}")
            raise

    async def close(self):
        if self._channel and not self._channel.is_closed:
            await self._channel.close()
        if self._connection and not self._connection.is_closed:
            await self._connection.close()
        logger.info("RabbitMQ connection closed.")

    async def publish(
        self, queue_name: str, message: BaseModel, exchange_name: str = ""
    ):
        if not self._channel or self._channel.is_closed:
            raise RuntimeError(
                "RabbitMQ client is not connected. Did you call connect()?"
            )

        body = message.model_dump_json().encode("utf-8")
        await self._channel.declare_queue(queue_name, durable=True)

        await self._channel.default_exchange.publish(
            aio_pika.Message(
                body=body,
                content_type="application/json",
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
                headers={"x-event-type": message.__class__.__name__},
            ),
            routing_key=queue_name,
        )

    async def subscribe(
        self, queue_name: str, handler: Callable[[T], Awaitable[None]], model: Type[T]
    ):
        if not self._channel or self._channel.is_closed:
            raise RuntimeError(
                "RabbitMQ client is not connected. Did you call connect()?"
            )

        queue = await self._channel.declare_queue(queue_name, durable=True)

        async def wrapper(message: AbstractIncomingMessage):
            async with message.process():
                try:
                    payload = json.loads(message.body)
                    event_object = model.model_validate(payload)
                    await handler(event_object)

                except Exception as e:
                    logger.error(f"Failed to process message: {e}")

        await queue.consume(wrapper)

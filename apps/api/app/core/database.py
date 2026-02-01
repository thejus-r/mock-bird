from motor.motor_asyncio import AsyncIOMotorClient


class Database:
    client: AsyncIOMotorClient | None = None


db = Database()


async def get_database():
    return db.client

import asyncio

from sqlalchemy import text

from app.db.base import Base
from app.db.session import engine

# IMPORT MODELS MANUALLY
from app.models.user import User
from app.models.document import Document
from app.models.grant import Grant


async def main():

    async with engine.begin() as conn:

        # create schema first
        await conn.execute(
            text("CREATE SCHEMA IF NOT EXISTS grants_svc")
        )

        # create all tables
        await conn.run_sync(Base.metadata.create_all)

    print("Tables created successfully")


asyncio.run(main())
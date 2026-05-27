
import asyncio
import sys

if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(
        asyncio.WindowsSelectorEventLoopPolicy()
    )

import uuid
import pytest_asyncio


from httpx import AsyncClient, ASGITransport

from sqlalchemy.pool import NullPool
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)
from sqlalchemy import text
from app.main import app
from app.db.base import Base
from app.db.session import get_db

from app.models.user import User
from app.models.document import Document


TEST_DATABASE_URL = (
    "postgresql+asyncpg://postgres:postgres123@localhost:5432/grants_db"
)


engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    poolclass=NullPool,
)


TestingSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_database():

    # ONLY create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # INSERT TEST DATA
    async with TestingSessionLocal() as session:

        # check Alice
        alice = await session.get(
            User,
            uuid.UUID("11111111-1111-1111-1111-111111111111")
        )

        if not alice:
            alice = User(
                id=uuid.UUID("11111111-1111-1111-1111-111111111111"),
                name="Alice",
            )
            session.add(alice)

        # check Bob
        bob = await session.get(
            User,
            uuid.UUID("22222222-2222-2222-2222-222222222222")
        )

        if not bob:
            bob = User(
                id=uuid.UUID("22222222-2222-2222-2222-222222222222"),
                name="Bob",
            )
            session.add(bob)


        # check document
        document = await session.get(
            Document,
            uuid.UUID("33333333-3333-3333-3333-333333333333")
        )

        if not document:
            document = Document(
                id=uuid.UUID("33333333-3333-3333-3333-333333333333"),
                title="Q1 Report",
            )
            session.add(document)

        await session.commit()

    yield

    await engine.dispose()





@pytest_asyncio.fixture
async def async_session():

    async with TestingSessionLocal() as session:

        # clear grants before each test
        await session.execute(
            text("DELETE FROM grants_svc.grants")
        )

        await session.commit()

        yield session

        await session.rollback()


@pytest_asyncio.fixture
async def client(async_session):

    async def override_get_db():
        yield async_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:

        yield ac

    app.dependency_overrides.clear()
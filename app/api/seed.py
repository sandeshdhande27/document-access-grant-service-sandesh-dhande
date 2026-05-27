import uuid
from fastapi import APIRouter, Depends
from sqlalchemy import text, insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.user import User
from app.models.document import Document

router = APIRouter()


@router.post("/seed")
async def seed_data(db: AsyncSession = Depends(get_db)):

    # CLEAN TABLES (IMPORTANT)
    await db.execute(text("DELETE FROM grants_svc.grants"))
    await db.execute(text("DELETE FROM grants_svc.users"))
    await db.execute(text("DELETE FROM grants_svc.documents"))

    users = [
        {"id": uuid.UUID("11111111-1111-1111-1111-111111111111"), "name": "Alice"},
        {"id": uuid.UUID("22222222-2222-2222-2222-222222222222"), "name": "Bob"},
        {"id": uuid.UUID("33333333-3333-3333-3333-333333333333"), "name": "Carol"},
    ]

    documents = [
        {"id": uuid.UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"), "title": "Q1 Report"},
        {"id": uuid.UUID("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"), "title": "Product Roadmap"},
        {"id": uuid.UUID("cccccccc-cccc-cccc-cccc-cccccccccccc"), "title": "Budget 2026"},
    ]

    await db.execute(insert(User), users)
    await db.execute(insert(Document), documents)

    await db.commit()

    return {"message": "Seed data inserted successfully"}
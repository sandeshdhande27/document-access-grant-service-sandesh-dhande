from datetime import datetime, timedelta, timezone
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

from app.models.grant import Grant
from app.models.user import User
from app.models.document import Document

from app.schemas.grant import GrantCheckResponse, GrantCreate, GrantResponse

router = APIRouter(
    prefix="/grants",
    tags=["Grants"],
)

# create grants
@router.post("", status_code=status.HTTP_201_CREATED)
async def create_grant(
    payload: GrantCreate,
    db: AsyncSession = Depends(get_db),
):

    # =========================================
    # RULE 1
    # Expiry at least 1 minute future
    # =========================================

    minimum_time = datetime.now(timezone.utc) + timedelta(minutes=1)

    if payload.expires_at <= minimum_time:

        raise HTTPException(
            status_code=400,
            detail="Expiry must be at least 1 minute in future",
        )

    # =========================================
    # FIND DOCUMENT
    # =========================================

    document_query = select(Document).where(
        Document.title == payload.document_name
    )

    document_result = await db.execute(document_query)

    document = document_result.scalar_one_or_none()

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    # =========================================
    # FIND GRANTEE USER
    # =========================================

    grantee_query = select(User).where(
        User.name == payload.grantee_name
    )

    grantee_result = await db.execute(grantee_query)

    grantee = grantee_result.scalar_one_or_none()

    if not grantee:

        raise HTTPException(
            status_code=404,
            detail="Grantee user not found",
        )

    # =========================================
    # FIND CREATOR USER
    # =========================================

    creator_query = select(User).where(
        User.name == payload.created_by_name
    )

    creator_result = await db.execute(creator_query)

    creator = creator_result.scalar_one_or_none()

    if not creator:

        raise HTTPException(
            status_code=404,
            detail="Creator user not found",
        )

    # =========================================
    # RULE 2
    # ONLY ONE ACTIVE GRANT
    # =========================================

    existing_grant_query = select(Grant).where(
        Grant.document_id == document.id,
        Grant.grantee_id == grantee.id,
        Grant.revoked_at.is_(None),
        Grant.expires_at > datetime.now(timezone.utc),
    )

    existing_result = await db.execute(existing_grant_query)

    existing_grant = existing_result.scalar_one_or_none()

    if existing_grant:

        raise HTTPException(
            status_code=400,
            detail="Active grant already exists",
        )

    # =========================================
    # CREATE GRANT
    # =========================================

    grant = Grant(
        id=uuid.uuid4(),
        document_id=document.id,
        grantee_id=grantee.id,
        created_by=creator.id,
        permission=payload.permission,
        expires_at=payload.expires_at,
    )

    db.add(grant)

    await db.commit()

    await db.refresh(grant)

    return {
        "grant_id": str(grant.id),
        "document_name": document.title,
        "grantee_name": grantee.name,
        "created_by_name": creator.name,
        "permission": grant.permission.value,
        "expires_at": grant.expires_at.isoformat(),
        "revoked_at": grant.revoked_at,
    }




# get all grants data
@router.get("", response_model=list[GrantResponse])
async def list_grants(
    db: AsyncSession = Depends(get_db),
):

    query = (
        select(
            Grant,
            Document.title,
            User.name,
        )
        .join(Document, Grant.document_id == Document.id)
        .join(User, Grant.grantee_id == User.id)
    )

    result = await db.execute(query)

    rows = result.all()

    response = []

    for grant, document_title, grantee_name in rows:

        creator_query = select(User).where(
            User.id == grant.created_by
        )

        creator_result = await db.execute(creator_query)

        creator = creator_result.scalar_one()

        response.append(
            GrantResponse(
                grant_id=grant.id,
                document_name=document_title,
                grantee_name=grantee_name,
                created_by_name=creator.name,
                permission=grant.permission,
                expires_at=grant.expires_at,
                revoked_at=grant.revoked_at,
            )
        )

    return response


# get grant data according to specific id
@router.get("/{grant_id}", response_model=GrantResponse)
async def get_single_grant(
    grant_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):

    query = (
        select(
            Grant,
            Document.title,
            User.name,
        )
        .join(Document, Grant.document_id == Document.id)
        .join(User, Grant.grantee_id == User.id)
        .where(Grant.id == grant_id)
    )

    result = await db.execute(query)

    row = result.first()

    if not row:

        raise HTTPException(
            status_code=404,
            detail="Grant not found",
        )

    grant, document_title, grantee_name = row

    # creator lookup

    creator_query = select(User).where(
        User.id == grant.created_by
    )

    creator_result = await db.execute(creator_query)

    creator = creator_result.scalar_one()

    return GrantResponse(
        grant_id=grant.id,
        document_name=document_title,
        grantee_name=grantee_name,
        created_by_name=creator.name,
        permission=grant.permission,
        expires_at=grant.expires_at,
        revoked_at=grant.revoked_at,
    )


# delete grant data from id
@router.delete("/{grant_id}")
async def revoke_grant(
    grant_id: uuid.UUID,
    revoked_by: str,
    db: AsyncSession = Depends(get_db),
):

    # =========================================
    # FIND GRANT
    # =========================================

    grant_query = select(Grant).where(
        Grant.id == grant_id
    )

    result = await db.execute(grant_query)

    grant = result.scalar_one_or_none()

    if not grant:

        raise HTTPException(
            status_code=404,
            detail="Grant not found",
        )

    # =========================================
    # CHECK ALREADY REVOKED
    # =========================================

    if grant.revoked_at is not None:

        raise HTTPException(
            status_code=400,
            detail="Grant already revoked",
        )

    # =========================================
    # CHECK EXPIRED
    # =========================================

    if grant.expires_at <= datetime.now(timezone.utc):

        raise HTTPException(
            status_code=400,
            detail="Cannot revoke expired grant",
        )

    # =========================================
    # FIND REVOKING USER
    # =========================================

    user_query = select(User).where(
        User.name == revoked_by
    )

    user_result = await db.execute(user_query)

    user = user_result.scalar_one_or_none()

    if not user:

        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    # =========================================
    # ONLY CREATOR CAN REVOKE
    # =========================================

    if user.id != grant.created_by:

        raise HTTPException(
            status_code=403,
            detail="Only creator can revoke grant",
        )

    # =========================================
    # REVOKE
    # =========================================

    grant.revoked_at = datetime.now(timezone.utc)

    await db.commit()

    return {
        "message": "Grant revoked successfully",
        "grant_id": str(grant.id),
    }


# check grant is active / revoked / expires
@router.get(
    "/{grant_id}/check",
    response_model=GrantCheckResponse,
)
async def check_grant_status(
    grant_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):

    query = select(Grant).where(
        Grant.id == grant_id
    )

    result = await db.execute(query)

    grant = result.scalar_one_or_none()

    if not grant:

        raise HTTPException(
            status_code=404,
            detail="Grant not found",
        )

    # =========================================
    # CHECK REVOKED
    # =========================================

    if grant.revoked_at is not None:

        return GrantCheckResponse(
            grant_id=grant.id,
            status="REVOKED",
        )

    # =========================================
    # CHECK EXPIRED
    # =========================================

    if grant.expires_at <= datetime.now(timezone.utc):

        return GrantCheckResponse(
            grant_id=grant.id,
            status="EXPIRED",
        )

    # =========================================
    # OTHERWISE ACTIVE
    # =========================================

    return GrantCheckResponse(
        grant_id=grant.id,
        status="ACTIVE",
    )
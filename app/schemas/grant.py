from datetime import datetime, timedelta, timezone
from pydantic import BaseModel, field_validator
from app.models.enums import PermissionEnum
from pydantic import ConfigDict


from enum import Enum
from uuid import UUID


# class PermissionEnum(str, Enum):
#     view = "view"
#     edit = "edit"
#     admin = "admin"





class GrantCreate(BaseModel):

    document_name: str
    grantee_name: str
    created_by_name: str
    permission: PermissionEnum
    expires_at: datetime

    @field_validator("expires_at")
    @classmethod
    def validate_expiry(cls, value):

        minimum_time = (
            datetime.now(timezone.utc)
            + timedelta(minutes=1)
        )

        if value <= minimum_time:

            raise ValueError(
                "Expiry must be at least 1 minute in future"
            )

        return value





class GrantResponse(BaseModel):

    grant_id: UUID

    document_name: str

    grantee_name: str

    created_by_name: str

    permission: PermissionEnum

    expires_at: datetime

    revoked_at: datetime | None


    model_config = ConfigDict(from_attributes=True)


class GrantCheckResponse(BaseModel):

    grant_id: UUID

    status: str
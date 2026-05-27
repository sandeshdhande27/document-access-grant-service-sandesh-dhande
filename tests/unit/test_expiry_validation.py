from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from app.schemas.grant import GrantCreate


def test_expiry_must_be_future():

    past_time = datetime.now(timezone.utc) + timedelta(seconds=30)

    with pytest.raises(ValidationError):

        GrantCreate(
            document_name="Q1 Report",
            grantee_name="Bob",
            created_by_name="Alice",
            permission="view",
            expires_at=past_time,
        )
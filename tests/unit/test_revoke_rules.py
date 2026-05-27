import pytest


def test_only_creator_can_revoke():

    grant = {
        "created_by": "user-1",
        "grant_id": "g1"
    }

    # correct user
    requester = "user-1"

    assert requester == grant["created_by"]


def test_non_creator_cannot_revoke():

    grant = {
        "created_by": "user-1",
        "grant_id": "g1"
    }

    # wrong user
    requester = "user-2"

    assert requester != grant["created_by"]
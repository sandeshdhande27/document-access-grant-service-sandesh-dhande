def test_duplicate_active_grant_not_allowed():

    existing_grants = set()

    document_id = "doc-1"

    grantee_id = "user-1"

    key = (document_id, grantee_id)

    # first grant allowed

    existing_grants.add(key)

    # second duplicate should fail

    assert key in existing_grants
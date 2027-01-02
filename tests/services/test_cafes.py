from datetime import datetime, timedelta

from app.enums import CafeStatus
from app.services.cafes import get_cafes_by_status
from tests.helpers import make_cafe


def test_get_cafes_by_status_returns_expected_cafes(db_session, user):
    pending_external_place_id = "pending_external_id"
    approved_external_place_id = "approved_external_id"

    make_cafe(db_session, user, pending_external_place_id, CafeStatus.PENDING)
    make_cafe(db_session, user, approved_external_place_id, CafeStatus.APPROVED)

    pending_cafes = get_cafes_by_status(CafeStatus.PENDING)

    assert len(pending_cafes) == 1
    assert pending_cafes[0].external_place_id == pending_external_place_id

    approved_cafes = get_cafes_by_status(CafeStatus.APPROVED)

    assert len(approved_cafes) == 1
    assert approved_cafes[0].external_place_id == approved_external_place_id


def test_get_cafes_returns_cafes_ordered(db_session, user):
    newer_id = "newer_id"
    older_id = "older_id"
    newer_time = datetime.now()
    older_time = newer_time - timedelta(hours=1)

    make_cafe(
        db_session,
        user,
        newer_id,
        status=CafeStatus.PENDING,
        created_at=newer_time,
    )
    make_cafe(
        db_session,
        user,
        older_id,
        status=CafeStatus.PENDING,
        created_at=older_time,
    )

    cafes = get_cafes_by_status(CafeStatus.PENDING)

    assert len(cafes) == 2
    assert cafes[0].external_place_id == older_id
    assert cafes[1].external_place_id == newer_id

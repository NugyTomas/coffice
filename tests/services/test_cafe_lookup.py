import copy

import pytest

from app.enums import CafePrice, CafeStatus, CoffeeQuality
from app.models import Cafe
from app.services.cafe_lookup import mark_existing_cafes


def make_cafe(db_session, user, external_place_id, status=CafeStatus.APPROVED):
    cafe = Cafe(
        external_place_id=external_place_id,
        name="Test",
        address="Testovaci 1",
        city="Brno",
        postal_code="602 00",
        latitude=49.2,
        longitude=16.6,
        coffee_quality=CoffeeQuality.UNKNOWN,
        price_level=CafePrice.UNKNOWN,
        status=status,
        submitted_by_id=user.id,
    )
    db_session.add(cafe)
    db_session.commit()


def geoapify_result(place_id, category="catering.cafe"):
    return {"category": category, "place_id": place_id}


def test_existing_approved_cafe_is_marked(db_session, user):
    external_place_id = "abc"
    make_cafe(db_session, user, external_place_id)
    data = {"results": [geoapify_result(external_place_id)]}

    marked_data = mark_existing_cafes(data)

    assert marked_data["results"][0]["coffice_status"] == "approved"


def test_existing_pending_cafe_is_marked(db_session, user):
    external_place_id = "abc"
    make_cafe(db_session, user, external_place_id, CafeStatus.PENDING)
    data = {"results": [geoapify_result(external_place_id)]}

    marked_data = mark_existing_cafes(data)

    assert marked_data["results"][0]["coffice_status"] == "pending"


def test_cafe_not_in_database_is_not_marked():
    data = {"results": [geoapify_result("abc")]}

    marked_data = mark_existing_cafes(data)

    assert "coffice_status" not in marked_data["results"][0]


def test_non_cafe_category_is_not_marked(db_session, user):
    external_place_id = "abc"
    make_cafe(db_session, user, external_place_id, CafeStatus.PENDING)
    data = {"results": [geoapify_result(external_place_id, "catering.restaurant")]}

    marked_data = mark_existing_cafes(data)

    assert "coffice_status" not in marked_data["results"][0]


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"results": []},
        {
            "results": [
                {
                    "category": "catering.cafe",
                }
            ]
        },
    ],
)
def test_edge_cases_return_data_unchanged(data):
    original = copy.deepcopy(data)
    marked_data = mark_existing_cafes(data)

    assert marked_data == original


def test_multiple_results_are_marked_correctly(db_session, user):
    known_cafe_external_place_id = "abc"
    unknown_cafe_external_place_id = "xyz"

    make_cafe(db_session, user, known_cafe_external_place_id)

    data = {
        "results": [
            geoapify_result(known_cafe_external_place_id),
            geoapify_result(unknown_cafe_external_place_id),
        ]
    }

    marked_data = mark_existing_cafes(data)

    assert marked_data["results"][0]["coffice_status"] == "approved"
    assert "coffice_status" not in marked_data["results"][1]


def test_restaurant_is_not_marked_when_cafe_and_restaurant_are_returned(db_session, user):
    external_place_id = "same-123"
    make_cafe(db_session, user, external_place_id)

    data = {
        "results": [
            geoapify_result(external_place_id),
            geoapify_result(external_place_id, "catering.restaurant"),
        ]
    }

    marked_data = mark_existing_cafes(data)

    assert marked_data["results"][0]["coffice_status"] == "approved"
    assert "coffice_status" not in marked_data["results"][1]

import pytest

from app.constants import ANONYMOUS_USER_ID
from app.enums import CafePrice, CafeStatus, CoffeeQuality
from app.models import Cafe
from app.services.cafe_lookup import mark_existing_cafes


def make_cafe(db_session, external_place_id, status=CafeStatus.APPROVED):
    cafe = Cafe(external_place_id=external_place_id, name="Test", address="Testovaci 1", city="Brno",
                postal_code="602 00", latitude=49.2, longitude=16.6,
                coffee_quality=CoffeeQuality.UNKNOWN, price_level=CafePrice.UNKNOWN,
                status=status, submitted_by_id=ANONYMOUS_USER_ID)
    db_session.add(cafe)
    db_session.commit()
    return cafe


def cafe_result(place_id, category="catering.cafe"):
    return {
        "category": category,
        "place_id": place_id
    }


def test_existing_approved_cafe_is_marked(db_session):
    external_place_id = "abc"
    make_cafe(db_session, external_place_id)
    data = {"results": [cafe_result(external_place_id)]}

    marked_data = mark_existing_cafes(data)

    assert marked_data.get("results")[0]["coffice_status"] == "approved"


def test_existing_pending_cafe_is_marked(db_session):
    external_place_id = "abc"
    make_cafe(db_session, external_place_id, CafeStatus.PENDING)
    data = {"results": [cafe_result(external_place_id)]}

    marked_data = mark_existing_cafes(data)

    assert marked_data.get("results")[0]["coffice_status"] == "pending"


def test_cafe_not_in_database_is_not_marked():
    data = {"results": [cafe_result("abc")]}

    marked_data = mark_existing_cafes(data)

    assert "coffice_status" not in marked_data["results"][0]


def test_non_cafe_category_is_not_marked(db_session):
    external_place_id = "abc"
    make_cafe(db_session, external_place_id, CafeStatus.PENDING)
    data = {"results": [cafe_result(external_place_id, "catering.restaurant")]}

    marked_data = mark_existing_cafes(data)

    assert "coffice_status" not in marked_data["results"][0]


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"results": []},
        {"results":
            [
                {
                    "category": "catering.cafe",
                }
            ]
        }
    ],
)
def test_edge_cases_return_data_unchanged(data):
    marked_data = mark_existing_cafes(data)

    assert marked_data == data


def test_multiple_results_are_marked_correctly(db_session):
    known_cafe_external_place_id = "abc"
    unknown_cafe_external_place_id = "xyz"

    make_cafe(db_session, known_cafe_external_place_id)

    data = {
        "results": [
            cafe_result(known_cafe_external_place_id),
            cafe_result(unknown_cafe_external_place_id)
        ]
    }

    marked_data = mark_existing_cafes(data)

    assert marked_data.get("results")[0]["coffice_status"] == "approved"
    assert "coffice_status" not in marked_data["results"][1]




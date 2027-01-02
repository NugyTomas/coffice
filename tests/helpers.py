from datetime import datetime
from io import BytesIO

from PIL import Image
from werkzeug.datastructures import FileStorage

from app.enums import CafePrice, CafeStatus, CoffeeQuality
from app.models import Cafe


def make_cafe(
    db_session,
    user,
    external_place_id,
    status=CafeStatus.APPROVED,
    name="Test",
    created_at=None,
):
    cafe = Cafe(
        external_place_id=external_place_id,
        name=name,
        address="Testovaci 1",
        city="Brno",
        postal_code="602 00",
        latitude=49.2,
        longitude=16.6,
        coffee_quality=CoffeeQuality.UNKNOWN,
        price_level=CafePrice.UNKNOWN,
        status=status,
        submitted_by_id=user.id,
        created_at=created_at or datetime.now(),
    )
    db_session.add(cafe)
    db_session.commit()

    return cafe


def make_photo(filename="photo.jpg", fmt="JPEG"):
    buffer = BytesIO()
    Image.new("RGB", (10, 10)).save(buffer, fmt)
    buffer.seek(0)

    return FileStorage(stream=buffer, filename=filename)


class FakeResponse:
    def __init__(self, data, status_code=200):
        self.data = data
        self.status_code = status_code

    def json(self):
        return self.data

    @property
    def ok(self):
        return self.status_code < 400


def capturing_fake_get(data, status=200):
    captured = {}

    def fake_get(url, params=None, timeout=None):
        captured["url"] = url
        captured["params"] = params
        captured["timeout"] = timeout
        return FakeResponse(data, status)

    return fake_get, captured

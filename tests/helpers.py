from io import BytesIO

from PIL import Image
from werkzeug.datastructures import FileStorage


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

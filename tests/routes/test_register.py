import pytest


@pytest.mark.parametrize("expected_element", [
    'name="username"',
    'name="email"',
    'name="password"',
    'name="confirm_password"',
])
def test_register_page_contains_form_fields(client, expected_element):
    response = client.get("/register")

    assert response.status_code == 200
    html = response.text

    assert expected_element in html

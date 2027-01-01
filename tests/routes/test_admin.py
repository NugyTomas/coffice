def test_admin_cafes_redirects_logged_out_user_to_login(client):
    response = client.get("/admin/cafes")

    assert response.status_code == 302
    assert response.headers["Location"] == "/login?next=/admin/cafes"


def test_non_admin_gets_403_on_admin_cafes(logged_in_client):
    response = logged_in_client.get("/admin/cafes")

    assert response.status_code == 403


def test_admin_can_open_admin_cafes(admin_client):
    response = admin_client.get("/admin/cafes")

    assert response.status_code == 200
    assert "Café administration | Coffice" in response.text


def test_admin_has_admin_in_navbar(admin_client):
    response = admin_client.get("/")

    assert 'href="/admin/cafes"' in response.text


def test_non_admin_does_not_have_admin_in_navbar(logged_in_client):
    response = logged_in_client.get("/")

    assert 'href="/admin/cafes"' not in response.text


def test_logged_out_user_does_not_have_admin_in_navbar(client):
    response = client.get("/")

    assert response.status_code == 200
    assert 'href="/admin/cafes"' not in response.text

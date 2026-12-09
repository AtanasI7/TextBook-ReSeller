from django.urls import reverse


def test_logout_returns_204_and_deletes_cookie(logged_in_client):
    response = logged_in_client.post(reverse("logout"))

    assert response.status_code == 204
    cookie = response.cookies["refresh_token"]
    assert cookie.value == ""
    assert cookie["max-age"] == 0
    assert cookie["path"] == "/api/auth/"


def test_refresh_after_logout_returns_401(logged_in_client):
    refresh_token = logged_in_client.cookies["refresh_token"].value
    logged_in_client.post(reverse("logout"))
    logged_in_client.cookies["refresh_token"] = refresh_token

    response = logged_in_client.post(reverse("token-refresh"))

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "token_not_valid"


def test_logout_twice_returns_204(logged_in_client):
    refresh_token = logged_in_client.cookies["refresh_token"].value
    logged_in_client.post(reverse("logout"))
    logged_in_client.cookies["refresh_token"] = refresh_token

    response = logged_in_client.post(reverse("logout"))

    assert response.status_code == 204


def test_logout_without_cookie_returns_204(api_client):
    response = api_client.post(reverse("logout"))

    assert response.status_code == 204


def test_logout_with_invalid_cookie_returns_204(api_client):
    api_client.cookies["refresh_token"] = "not-a-real-token"

    response = api_client.post(reverse("logout"))

    assert response.status_code == 204


def test_schema_contains_logout_endpoint(api_client):
    response = api_client.get(reverse("schema"), {"format": "json"})

    assert "/api/auth/logout/" in response.json()["paths"]

import pytest
from django.urls import reverse
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken


@pytest.fixture
def logged_in_client(api_client, user):
    """An API client that has the refresh cookie from a real login."""
    api_client.post(
        reverse("token"),
        {"email": "ivan@example.com", "password": "s3cret-pass"},
        format="json",
    )
    return api_client


def test_refresh_returns_new_access_token(logged_in_client, user):
    response = logged_in_client.post(reverse("token-refresh"))

    assert response.status_code == 200
    body = response.json()
    assert list(body) == ["access"]
    assert AccessToken(body["access"])["user_id"] == str(user.id)


def test_refresh_sets_new_refresh_cookie(logged_in_client):
    old_token = logged_in_client.cookies["refresh_token"].value

    response = logged_in_client.post(reverse("token-refresh"))

    cookie = response.cookies["refresh_token"]
    assert cookie.value != old_token
    assert cookie["httponly"] is True


def test_old_refresh_token_is_rejected_after_rotation(logged_in_client):
    old_token = logged_in_client.cookies["refresh_token"].value
    logged_in_client.post(reverse("token-refresh"))
    logged_in_client.cookies["refresh_token"] = old_token

    response = logged_in_client.post(reverse("token-refresh"))

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "token_not_valid"


def test_refresh_without_cookie_returns_401(api_client):
    response = api_client.post(reverse("token-refresh"))

    assert response.status_code == 401
    assert response.json() == {
        "error": {
            "code": "not_authenticated",
            "message": "Refresh token cookie is missing.",
            "fields": {},
        }
    }


def test_refresh_with_invalid_cookie_returns_401(api_client):
    api_client.cookies["refresh_token"] = "not-a-real-token"

    response = api_client.post(reverse("token-refresh"))

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "token_not_valid"


def test_refresh_ignores_token_in_body(api_client, user):
    data = {"refresh": str(RefreshToken.for_user(user))}

    response = api_client.post(reverse("token-refresh"), data, format="json")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"


def test_refresh_for_inactive_user_returns_401(logged_in_client, user):
    user.is_active = False
    user.save()

    response = logged_in_client.post(reverse("token-refresh"))

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "no_active_account"


def test_schema_contains_refresh_endpoint(api_client):
    response = api_client.get(reverse("schema"), {"format": "json"})

    assert "/api/auth/token/refresh/" in response.json()["paths"]

import pytest
from django.urls import reverse
from rest_framework_simplejwt.tokens import AccessToken


@pytest.fixture
def login_data():
    return {"email": "ivan@example.com", "password": "s3cret-pass"}


def test_login_returns_only_access_token(api_client, user, login_data):
    response = api_client.post(reverse("token"), login_data, format="json")

    assert response.status_code == 200
    body = response.json()
    assert list(body) == ["access"]
    assert AccessToken(body["access"])["user_id"] == str(user.id)


def test_login_sets_httponly_refresh_cookie(api_client, user, login_data):
    response = api_client.post(reverse("token"), login_data, format="json")

    cookie = response.cookies["refresh_token"]
    assert cookie.value
    assert cookie["httponly"] is True
    assert cookie["samesite"] == "Lax"
    assert cookie["path"] == "/api/auth/"
    assert cookie["max-age"] == 7 * 24 * 60 * 60


def test_login_cookie_is_secure_when_enabled(api_client, user, login_data, settings):
    settings.REFRESH_COOKIE_SECURE = True

    response = api_client.post(reverse("token"), login_data, format="json")

    assert response.cookies["refresh_token"]["secure"] is True


def test_login_email_is_case_insensitive(api_client, user, login_data):
    login_data["email"] = "IVAN@Example.com"

    response = api_client.post(reverse("token"), login_data, format="json")

    assert response.status_code == 200


@pytest.mark.parametrize(
    "email, password",
    [
        ("ivan@example.com", "wrong-pass"),
        ("nobody@example.com", "s3cret-pass"),
    ],
)
def test_login_wrong_credentials_returns_401(api_client, user, email, password):
    data = {"email": email, "password": password}

    response = api_client.post(reverse("token"), data, format="json")

    assert response.status_code == 401
    assert response.json() == {
        "error": {
            "code": "no_active_account",
            "message": "No active account found with the given credentials",
            "fields": {},
        }
    }
    assert "refresh_token" not in response.cookies


def test_login_inactive_user_returns_401(api_client, user, login_data):
    user.is_active = False
    user.save()

    response = api_client.post(reverse("token"), login_data, format="json")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "no_active_account"


def test_login_unverified_user_can_log_in(api_client, user, login_data):
    assert user.is_verified is False

    response = api_client.post(reverse("token"), login_data, format="json")

    assert response.status_code == 200


@pytest.mark.django_db
def test_login_missing_fields_returns_400(api_client):
    response = api_client.post(reverse("token"), {}, format="json")

    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert set(error["fields"]) == {"email", "password"}


def test_login_updates_last_login(api_client, user, login_data):
    assert user.last_login is None

    api_client.post(reverse("token"), login_data, format="json")

    user.refresh_from_db()
    assert user.last_login is not None


def test_schema_contains_login_endpoint(api_client):
    response = api_client.get(reverse("schema"), {"format": "json"})

    assert "/api/auth/token/" in response.json()["paths"]

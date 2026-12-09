import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


@pytest.mark.django_db
def test_register_returns_201_without_password(api_client, register_data):
    response = api_client.post(reverse("register"), register_data, format="json")

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"id", "email", "display_name", "is_verified"}
    assert body["email"] == "maria@example.com"
    assert body["is_verified"] is False


@pytest.mark.django_db
def test_register_saves_user_with_hashed_password(api_client, register_data):
    api_client.post(reverse("register"), register_data, format="json")

    user = User.objects.get(email="maria@example.com")
    assert user.password != "s3cret-pass-123"
    assert user.check_password("s3cret-pass-123")
    assert user.profile.display_name == "Maria"


@pytest.mark.django_db
def test_register_ignores_is_verified_from_client(api_client, register_data):
    register_data["is_verified"] = True

    api_client.post(reverse("register"), register_data, format="json")

    assert User.objects.get(email="maria@example.com").is_verified is False


def test_register_taken_email_returns_unified_error(api_client, user, register_data):
    register_data["email"] = "IVAN@example.com"

    response = api_client.post(reverse("register"), register_data, format="json")

    assert response.status_code == 400
    assert response.json() == {
        "error": {
            "code": "validation_error",
            "message": "Invalid data",
            "fields": {"email": ["A user with this email already exists."]},
        }
    }


@pytest.mark.django_db
def test_register_weak_password_returns_400(api_client, register_data):
    register_data["password"] = "12345678"

    response = api_client.post(reverse("register"), register_data, format="json")

    assert response.status_code == 400
    assert list(response.json()["error"]["fields"]) == ["password"]


@pytest.mark.django_db
def test_register_missing_fields_returns_400(api_client):
    response = api_client.post(reverse("register"), {}, format="json")

    assert response.status_code == 400
    assert set(response.json()["error"]["fields"]) == {
        "email",
        "password",
        "display_name",
    }


def test_register_get_returns_405(api_client):
    response = api_client.get(reverse("register"))

    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"


def test_schema_contains_register_endpoint(api_client):
    response = api_client.get(reverse("schema"), {"format": "json"})

    assert "/api/auth/register/" in response.json()["paths"]

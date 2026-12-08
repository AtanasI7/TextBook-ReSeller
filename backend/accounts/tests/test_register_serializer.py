import pytest

from accounts.serializers import RegisterSerializer


@pytest.fixture
def register_data():
    return {
        "email": "Maria@Example.com",
        "password": "s3cret-pass-123",
        "display_name": "Maria",
    }


@pytest.mark.django_db
def test_register_creates_user_with_profile(register_data):
    serializer = RegisterSerializer(data=register_data)
    serializer.is_valid(raise_exception=True)

    user = serializer.save()

    assert user.email == "maria@example.com"
    assert user.check_password("s3cret-pass-123")
    assert not user.is_verified
    assert user.profile.display_name == "Maria"


@pytest.mark.django_db
def test_register_output_hides_password(register_data):
    serializer = RegisterSerializer(data=register_data)
    serializer.is_valid(raise_exception=True)

    user = serializer.save()

    assert serializer.data == {
        "id": user.id,
        "email": "maria@example.com",
        "display_name": "Maria",
        "is_verified": False,
    }


@pytest.mark.django_db
def test_register_rejects_taken_email_ignoring_case(user, register_data):
    register_data["email"] = "IVAN@example.com"

    serializer = RegisterSerializer(data=register_data)

    assert not serializer.is_valid()
    assert list(serializer.errors) == ["email"]


@pytest.mark.django_db
@pytest.mark.parametrize("password", ["12345678", "short1!", "maria@example.com"])
def test_register_rejects_weak_password(register_data, password):
    register_data["password"] = password

    serializer = RegisterSerializer(data=register_data)

    assert not serializer.is_valid()
    assert list(serializer.errors) == ["password"]


@pytest.mark.django_db
def test_register_requires_display_name(register_data):
    register_data["display_name"] = ""

    serializer = RegisterSerializer(data=register_data)

    assert not serializer.is_valid()
    assert list(serializer.errors) == ["display_name"]

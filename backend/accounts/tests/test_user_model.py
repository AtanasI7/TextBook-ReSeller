import pytest
from django.contrib.auth import authenticate, get_user_model
from django.db import IntegrityError

User = get_user_model()


def test_create_user_hashes_password(user):
    assert user.password != "s3cret-pass"
    assert user.check_password("s3cret-pass")


def test_create_user_has_safe_defaults(user):
    assert user.is_active
    assert not user.is_verified
    assert not user.is_staff
    assert not user.is_superuser


@pytest.mark.django_db
def test_create_user_lowercase_email():
    user = User.objects.create_user(email=" Ivan@Example.COM ", password="pass")

    assert user.email == "ivan@example.com"


def test_create_user_without_email_raises_error():
    with pytest.raises(ValueError):
        User.objects.create_user(email="", password="s3cret-pass")


def test_email_is_unique_ignoring_case(user):
    with pytest.raises(IntegrityError):
        User.objects.create_user(email="IVAN@example.com", password="other-pass")


def test_login_with_email_ignores_case(user):
    logged_in = authenticate(username="Ivan@example.com", password="s3cret-pass")

    assert logged_in == user


@pytest.mark.django_db
def test_create_superuser_sets_admin_flags():
    admin = User.objects.create_superuser(
        email="admin@example.com", password="s3cret-pass"
    )

    assert admin.is_staff
    assert admin.is_superuser
    assert admin.is_verified


def test_clean_lowercases_email():
    user = User(email="Ivan@Example.com")

    user.clean()

    assert user.email == "ivan@example.com"


def test_str_returns_email():
    user = User(email="ivan@example.com")

    assert str(user) == "ivan@example.com"

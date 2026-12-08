import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient


@pytest.fixture
def user(db):
    return get_user_model().objects.create_user(
        email="ivan@example.com", password="s3cret-pass"
    )


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def register_data():
    return {
        "email": "Maria@Example.com",
        "password": "s3cret-pass-123",
        "display_name": "Maria",
    }

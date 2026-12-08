from django.urls import reverse
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.test import APIClient

from core.exceptions import api_exception_handler


def test_validation_error_uses_unified_format():
    exc = ValidationError({"email": ["This field is required."]})

    response = api_exception_handler(exc, context={})

    assert response.status_code == 400
    assert response.data == {
        "error": {
            "code": "validation_error",
            "message": "Invalid data",
            "fields": {"email": ["This field is required."]},
        }
    }


def test_validation_error_without_field_goes_to_non_field_errors():
    exc = ValidationError(["Something went wrong."])

    response = api_exception_handler(exc, context={})

    assert response.data["error"]["fields"] == {
        "non_field_errors": ["Something went wrong."]
    }


def test_not_found_uses_its_own_code():
    response = api_exception_handler(NotFound(), context={})

    assert response.status_code == 404
    assert response.data["error"]["code"] == "not_found"
    assert response.data["error"]["fields"] == {}


def test_unexpected_error_is_left_to_django():
    response = api_exception_handler(ZeroDivisionError(), context={})

    assert response is None


def test_wrong_method_returns_unified_error():
    client = APIClient()

    response = client.post(reverse("health"))

    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"

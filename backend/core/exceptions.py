from rest_framework.exceptions import ValidationError
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    if isinstance(exc, ValidationError):
        code = "validation_error"
        message = "Invalid data"
        if isinstance(response.data, dict):
            fields = response.data
        else:
            fields = {"non_field_errors": response.data}
    else:
        detail = response.data["detail"]
        code = detail.code
        message = str(detail)
        fields = {}

    response.data = {"error": {"code": code, "message": message, "fields": fields}}
    return response

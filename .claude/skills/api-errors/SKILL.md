---
name: api-errors
description: Use when writing or changing a DRF endpoint, serializer validation or API tests in the TextBook-ReSeller backend. Gives the one error format every API response uses and how to raise errors so they follow it.
---

# API errors

Every error from the API has the same JSON shape. The frontend reads only this shape, so never invent another one.

```json
{
  "error": {
    "code": "validation_error",
    "message": "Invalid data",
    "fields": {"email": ["A user with this email already exists."]}
  }
}
```

- `code`: a short machine-readable string. `validation_error` for invalid input, otherwise DRF's own code (`not_authenticated`, `permission_denied`, `not_found`, `method_not_allowed`, `throttled`, `parse_error`, ...).
- `message`: short human-readable text.
- `fields`: errors per input field, each a list of strings. Errors not tied to one field go under `non_field_errors`. Empty `{}` for errors that are not about input.

## How it works

`core/exceptions.py` has `api_exception_handler`, set as `REST_FRAMEWORK["EXCEPTION_HANDLER"]` in `config/settings/base.py`. It calls DRF's default handler and rewrites the body into the shape above. Exceptions DRF does not know (bugs) return `None` and become a normal 500. Do not catch them to hide bugs.

## Rules

- Raise errors, do not build error responses by hand. Never `return Response({"error": ...}, status=400)` from a view.
- Invalid input: raise `serializers.ValidationError` in the serializer. Use `validate_<field>` for one field and `validate` for checks that need several fields. To attach an error to a field from `validate`, raise `ValidationError({"<field>": [...]})`.
- Convert Django's `ValidationError` (for example from `password_validation`) into DRF's, under the right field key.
- Other errors: raise the DRF exception that matches the status code (`NotFound`, `PermissionDenied`, ...). For a new kind of error, subclass `APIException` with `status_code`, `default_detail` and `default_code`.
- Status codes as intended: 400 invalid input, 401 not logged in, 403 not allowed, 404 not found or hidden from this user, 405 wrong method, 429 too many requests.

## Tests

For every endpoint, test at least one error response and check:

- the status code
- `response.json()["error"]["code"]`
- which fields have errors, e.g. `set(response.json()["error"]["fields"]) == {"email"}`

Do not assert Django's exact message texts unless the message is our own.

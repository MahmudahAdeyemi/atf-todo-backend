"""Turn every error into the same simple shape: {"detail": "Message to show the user"}."""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions import AppError, AuthenticationError

_FIELD_LABELS = {"email": "Email", "password": "Password", "name": "List name", "text": "Item text"}


def _validation_message(errors: list[dict]) -> str:
    """Pick the first validation error and say it in plain words."""
    first = errors[0] if errors else {}
    field = str(first.get("loc", ["", ""])[-1])
    label = _FIELD_LABELS.get(field, field.capitalize() or "Request")
    err_type = first.get("type", "")
    ctx = first.get("ctx") or {}

    if err_type == "missing" or (err_type == "string_too_short" and ctx.get("min_length") == 1):
        return f"{label} is required."
    if err_type == "string_too_short":
        return f"{label} must be at least {ctx.get('min_length')} characters."
    if err_type == "string_too_long":
        return f"{label} must be at most {ctx.get('max_length')} characters."
    if field == "email":
        return "Please enter a valid email address."
    if err_type == "value_error":
        return str(ctx.get("error") or first.get("msg", "Invalid request."))
    return first.get("msg", "Invalid request.")


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(_request: Request, exc: AppError):
        headers = {"WWW-Authenticate": "Bearer"} if isinstance(exc, AuthenticationError) else None
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message}, headers=headers)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_request: Request, exc: RequestValidationError):
        errors = exc.errors()
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={
                "detail": _validation_message(errors),
                # Full list kept for debugging.
                "errors": [{"loc": e.get("loc"), "msg": e.get("msg"), "type": e.get("type")} for e in errors],
            },
        )

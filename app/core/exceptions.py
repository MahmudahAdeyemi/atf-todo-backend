"""Errors the business logic can raise.

Services raise these without knowing anything about HTTP.
app/core/error_handlers.py turns them into JSON responses:
    {"detail": "List not found."}  with the right status code.
"""


class AppError(Exception):
    status_code = 400

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409


class AuthenticationError(AppError):
    status_code = 401

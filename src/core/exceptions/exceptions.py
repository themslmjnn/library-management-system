from fastapi import status


class AppException(Exception):
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "INTERNAL_SERVER_ERROR"
    detail: str = "Internal server error"

    def __init__(self, detail: str | None = None) -> None:
        if detail is not None:
            self.detail = detail

        super().__init__(self.detail)


# HTTP401
class InvalidCredentialsError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Invalid credentials"
    error_code = "INVALID_CREDENTIALS"


class InvalidAccessTokenError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Invalid access token"
    error_code = "INVALID_ACCESS_TOKEN"


class ExpiredAccessTokenError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Expired access token"
    error_code = "EXPIRED_ACCESS_TOKEN"


class AccountInactiveError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Account is inactive"
    error_code = "ACCOUNT_INACTIVE"


# HTTP403
class AccessDeniedError(AppException):
    status_code = status.HTTP_403_FORBIDDEN
    detail = "Access denied"
    error_code = "ACCESS_DENIED"

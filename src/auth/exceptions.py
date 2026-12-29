from fastapi import status

from src.core.exceptions.exceptions import AppException


class IncorrectCurrentPasswordError(AppException):
    status_code = status.HTTP_400_BAD_REQUEST
    detail = "Incorrect current password"
    error_code = "INCORRECT_CURRENT_PASSWORD"


class SamePasswordError(AppException):
    status_code = status.HTTP_400_BAD_REQUEST
    detail = "New password should not match current one"
    error_code = "SAME_PASSWORD"

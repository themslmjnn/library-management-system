from typing import Any

from pydantic import BaseModel

from src.utils.exception_constants import HTTP400
from utils.exceptions import NoChangesDetectedError


def update_object(instance: Any, request: BaseModel) -> None:
    changed = False

    for field, value in request.model_dump(exclude_unset=True).items():
        if getattr(instance, field) != value:
            setattr(instance, field, value)
            changed = True

    if not changed:
        raise NoChangesDetectedError(HTTP400.NO_CHANGES_DETECTED)

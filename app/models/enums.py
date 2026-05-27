from enum import Enum


class PermissionEnum(str, Enum):
    VIEW = "view"
    EDIT = "edit"
    ADMIN = "admin"
from django.db.backends.base import base as _base

_base.BaseDatabaseWrapper.check_database_version_supported = lambda self: None

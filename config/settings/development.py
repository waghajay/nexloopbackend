"""Development settings."""
from .base import *  # noqa: F401,F403

DEBUG = True

ALLOWED_HOSTS = ["*"]

# Relax CORS in dev so the local frontend placeholder works.
CORS_ALLOW_ALL_ORIGINS = True
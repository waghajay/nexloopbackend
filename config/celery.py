"""Celery application configuration for NEXLOOP EduTech backend.

The Celery app is created here and autodiscovers tasks from all installed
Django apps. In Phase 1 there are no tasks yet; the wiring is verified by
the worker booting successfully.
"""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("nexloop")

# Read Celery-related settings from Django settings, prefixed with CELERY_.
app.config_from_object("django.conf:settings", namespace="CELERY")

# Autodiscover tasks.py in every installed app.
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """Trivial task used only to verify worker boot in Phase 1."""
    print(f"Request: {self.request!r}")
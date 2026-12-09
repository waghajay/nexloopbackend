from django.apps import AppConfig

class InternshipsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.internships"  # <--- Change this line
    verbose_name = "Internships"
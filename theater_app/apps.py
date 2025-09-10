from django.apps import AppConfig
from django.conf import settings

class TheaterAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'theater_app'

    def ready(self):
        if getattr(settings, 'ENABLE_EMAIL_SIGNALS', False):
            import theater_app.signals  # noqa

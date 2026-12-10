from django.apps import AppConfig
from importlib import import_module


class AnswersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'answers'

    def ready(self):
        import_module('.signals', package=self.name)

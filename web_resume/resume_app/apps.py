from django.apps import AppConfig


class ResumeAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'web_resume.resume_app'

    def ready(self):
        from . import signals

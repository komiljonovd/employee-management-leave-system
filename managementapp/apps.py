from django.apps import AppConfig


class ManagementappConfig(AppConfig):
    name = 'managementapp'
    verbose_name = 'Management'

    def ready(self):
        from . import signals
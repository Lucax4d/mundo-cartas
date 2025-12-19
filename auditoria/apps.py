from django.apps import AppConfig


class AuditoriaConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'auditoria'
    verbose_name = 'Sistema de Auditoría'
    
    def ready(self):
        """Importar signals cuando la app esté lista"""
        import auditoria.signals  # noqa

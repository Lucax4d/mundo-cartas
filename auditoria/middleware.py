from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone
from .models import LogSesion


class AuditoriaNavegacionMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if not request.user.is_authenticated:
            return None
        sesion_id = request.session.get('auditoria_sesion_id')
        if sesion_id:
            try:
                sesion = LogSesion.objects.get(id=sesion_id)
                pagina_actual = {
                    'url': request.path,
                    'metodo': request.method,
                    'timestamp': timezone.now().isoformat(),
                }
                if not isinstance(sesion.paginas_visitadas, list):
                    sesion.paginas_visitadas = []
                sesion.paginas_visitadas.append(pagina_actual)
                if len(sesion.paginas_visitadas) > 50:
                    sesion.paginas_visitadas = sesion.paginas_visitadas[-50:]
                sesion.save(update_fields=['paginas_visitadas'])
            except LogSesion.DoesNotExist:
                pass
        return None

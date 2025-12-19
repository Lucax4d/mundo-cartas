import json
from decimal import Decimal
from django.db.models.signals import post_save, pre_save, post_delete
from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone
from .models import LogAccion, LogSesion, PerfilComportamientoCliente

from decimal import Decimal

def convert_decimals_to_float(obj):
    """
    Convierte recursivamente todos los Decimals en un objeto a float.
    Maneja dicts, listas y valores individuales.
    """
    if isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, dict):
        return {key: convert_decimals_to_float(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_decimals_to_float(item) for item in obj]
    elif isinstance(obj, tuple):
        return tuple(convert_decimals_to_float(item) for item in obj)
    return obj



def obtener_info_request(request):
    if not request:
        return None, None
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    ip = x_forwarded_for.split(',')[0] if x_forwarded_for else request.META.get('REMOTE_ADDR')
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    return ip, user_agent


def serializar_modelo(instancia, campos_excluir=None):
    if campos_excluir is None:
        campos_excluir = ['password', 'created_at', 'updated_at']
    datos = {}
    for campo in instancia._meta.fields:
        if campo.name not in campos_excluir:
            valor = getattr(instancia, campo.name)
            if hasattr(valor, 'isoformat'):
                datos[campo.name] = valor.isoformat()
            elif hasattr(valor, 'pk'):
                datos[campo.name] = valor.pk
            else:
                datos[campo.name] = valor
    return datos



# Helper function para serializar Decimals a JSON
def decimal_default(obj):
    """Convierte Decimal a float para serialización JSON"""
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")

def serialize_with_decimals(data):
    """Serializa datos con Decimals a JSON string"""
    return json.dumps(data, default=decimal_default)

# @receiver(pre_save, sender='inventario.Producto')  # TEMPORALMENTE DESHABILITADO
# def producto_pre_save(sender, instance, **kwargs):
#     if instance.pk:
#         try:
#             instancia_anterior = sender.objects.get(pk=instance.pk)
#             instance._estado_anterior = serializar_modelo(instancia_anterior)
#         except sender.DoesNotExist:
#             instance._estado_anterior = None
#     else:
#         instance._estado_anterior = None


# @receiver(post_save, sender='inventario.Producto')  # TEMPORALMENTE DESHABILITADO
# def producto_post_save(sender, instance, created, **kwargs):
#     usuario = getattr(instance, '_usuario_modificador', None)
#     accion = 'CREATE' if created else 'UPDATE'
#     descripcion = f"Producto '{instance.nombre}' {'creado' if created else 'modificado'}"
#     datos_despues = serializar_modelo(instance)
#     datos_antes = getattr(instance, '_estado_anterior', None) if not created else None
#     criticidad = 'LOW'
#     if not created and datos_antes:
#         if datos_antes.get('precio') != datos_despues.get('precio'):
#             criticidad = 'HIGH'
#             descripcion += f" - Precio cambió de ${datos_antes['precio']} a ${datos_despues['precio']}"
#         if datos_antes.get('stock_actual') != datos_despues.get('stock_actual'):
#             criticidad = 'MEDIUM'
#             cambio_stock = datos_despues['stock_actual'] - datos_antes['stock_actual']
#             descripcion += f" - Stock cambió en {cambio_stock:+d} unidades"
#     LogAccion.objects.create(
#         usuario=usuario,
#         accion=accion,
#         content_type=ContentType.objects.get_for_model(instance),
#         object_id=instance.pk,
#         descripcion=descripcion,
#         datos_antes=datos_antes,
#         datos_despues=datos_despues,
#         modulo='inventario',
#         criticidad=criticidad
#     )


# @receiver(post_delete, sender='inventario.Producto')  # TEMPORALMENTE DESHABILITADO
# def producto_post_delete(sender, instance, **kwargs):
#     usuario = getattr(instance, '_usuario_eliminador', None)
#     LogAccion.objects.create(
#         usuario=usuario,
#         accion='DELETE',
#         content_type=ContentType.objects.get_for_model(instance),
#         object_id=instance.pk,
#         descripcion=f"Producto '{instance.nombre}' eliminado",
#         datos_antes=serializar_modelo(instance),
#         modulo='inventario',
#         criticidad='HIGH'
#     )


# @receiver(user_logged_in)  # TEMPORALMENTE DESHABILITADO
# def registrar_login(sender, request, user, **kwargs):
#     ip, user_agent = obtener_info_request(request)
#     sesion = LogSesion.objects.create(
#         usuario=user,
#         session_key=request.session.session_key,
#         ip_address=ip,
#         user_agent=user_agent
#     )
#     request.session['auditoria_sesion_id'] = sesion.id
#     LogAccion.objects.create(
#         usuario=user,
#         accion='LOGIN',
#         descripcion=f"Usuario {user.username} inició sesión",
#         ip_address=ip,
#         user_agent=user_agent,
#         modulo='autenticacion',
#         criticidad='LOW'
#     )


# @receiver(user_logged_out)  # TEMPORALMENTE DESHABILITADO
# def registrar_logout(sender, request, user, **kwargs):
#     ip, user_agent = obtener_info_request(request)
#     sesion_id = request.session.get('auditoria_sesion_id')
#     if sesion_id:
#         try:
#             sesion = LogSesion.objects.get(id=sesion_id)
#             sesion.logout_timestamp = timezone.now()
#             sesion.calcular_duracion()
#         except LogSesion.DoesNotExist:
#             pass
#     if user:
#         LogAccion.objects.create(
#             usuario=user,
#             accion='LOGOUT',
#             descripcion=f"Usuario {user.username} cerró sesión",
#             ip_address=ip,
#             user_agent=user_agent,
#             modulo='autenticacion',
#             criticidad='LOW'
#     )

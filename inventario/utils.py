# inventario/utils.py

from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps
from django.db.models import F

from inventario.models import Producto, Alerta


from django.db.models import F
from inventario.models import Producto, Alerta


def generar_alertas_stock():
    """
    Genera alertas para productos con stock bajo.
    No duplica alertas existentes.
    Resuelve alertas cuando el stock se normaliza.
    """

    productos_bajo_stock = Producto.objects.filter(
        stock_actual__lt=F('stock_minimo'),
        activo=True
    )

    for producto in productos_bajo_stock:
        Alerta.objects.get_or_create(
            producto=producto,
            resuelta=False,
            defaults={
                'mensaje': f'{producto.nombre} tiene bajo stock ({producto.stock_actual})'
            }
        )

    Alerta.objects.filter(
        resuelta=False,
        producto__stock_actual__gte=F('producto__stock_minimo')
    ).update(resuelta=True)



# =====================================================
# 🔐 MIXIN PARA VISTAS BASADAS EN CLASES
# =====================================================
class SoloAdminOVendedorMixin:
    """
    Permite acceso solo a administradores, staff o vendedores.
    """

    def dispatch(self, request, *args, **kwargs):

        if not request.user.is_authenticated:
            messages.warning(request, "Debes iniciar sesión para continuar.")
            return redirect('usuarios:login')

        if getattr(request.user, 'es_comprador', False):
            messages.warning(request, "No tienes permisos para acceder a esta sección.")
            return redirect('inventario:cliente_dashboard')

        if not (
            request.user.is_staff
            or getattr(request.user, 'es_admin', False)
            or getattr(request.user, 'es_vendedor', False)
        ):
            messages.warning(request, "No tienes permisos para acceder a esta sección.")
            return redirect('inventario:landing')

        return super().dispatch(request, *args, **kwargs)


# =====================================================
# 🔐 DECORADORES
# =====================================================
def solo_admin_o_vendedor(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):

        if not request.user.is_authenticated:
            messages.warning(request, "Debes iniciar sesión para continuar.")
            return redirect('usuarios:login')

        if getattr(request.user, 'es_comprador', False):
            messages.warning(request, "No tienes permisos para acceder a esta sección.")
            return redirect('inventario:cliente_dashboard')

        if not (
            request.user.is_staff
            or getattr(request.user, 'es_admin', False)
            or getattr(request.user, 'es_vendedor', False)
        ):
            messages.warning(request, "No tienes permisos para acceder a esta sección.")
            return redirect('inventario:landing')

        return view_func(request, *args, **kwargs)

    return _wrapped_view


def solo_comprador(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):

        if not request.user.is_authenticated:
            messages.warning(request, "Debes iniciar sesión primero.")
            return redirect('usuarios:login')

        if not getattr(request.user, 'es_comprador', False):
            messages.error(request, "Solo los clientes pueden realizar esta acción.")

            if (
                request.user.is_staff
                or getattr(request.user, 'es_admin', False)
                or getattr(request.user, 'es_vendedor', False)
            ):
                return redirect('inventario:dashboard')

            return redirect('inventario:landing')

        return view_func(request, *args, **kwargs)

    return _wrapped_view

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import F, ExpressionWrapper, DecimalField
from stock.models import MovimientoStock
from inventario.utils import solo_admin_o_vendedor


# ==========================================================
# 💰 VENTAS
# ==========================================================

@solo_admin_o_vendedor
def ventas_lista(request):
    """
    Muestra todas las ventas registradas (MovimientoStock tipo SALIDA)
    """
    # Obtener todos los movimientos de SALIDA (ventas)
    ventas = MovimientoStock.objects.filter(
        tipo='SALIDA'
    ).select_related(
        'producto', 'usuario'
    ).annotate(
        # Calcular el total de cada venta (precio * cantidad)
        total_venta=ExpressionWrapper(
            F('producto__precio') * F('cantidad'),
            output_field=DecimalField(max_digits=10, decimal_places=2)
        )
    ).order_by('-fecha')
    
    # Calcular el total general
    total_general = sum(v.total_venta for v in ventas if v.total_venta)
    
    return render(request, 'ventas/ventas_lista.html', {
        'ventas': ventas,
        'total_general': total_general,
    })


@solo_admin_o_vendedor
def venta_detalle(request, movimiento_id):
    """
    Muestra el detalle de una venta específica
    """
    movimiento = get_object_or_404(
        MovimientoStock.objects.select_related('producto', 'usuario', 'proveedor'),
        id=movimiento_id,
        tipo='SALIDA'
    )
    
    # Calcular el total de esta venta
    total = movimiento.producto.precio * movimiento.cantidad
    
    return render(request, 'ventas/venta_detalle.html', {
        'movimiento': movimiento,
        'total': total,
    })

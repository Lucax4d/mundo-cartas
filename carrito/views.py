# carrito/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from inventario.models import Producto, Venta, MovimientoStock, Proveedor # ← Desde inventario
from inventario.utils import solo_admin_o_vendedor
from .carrito import Carrito
from django.contrib.auth.decorators import login_required
from django.db.models import F, Q
from stock.models import MovimientoStock


def carrito_ver(request):
    carrito = request.session.get("carrito", {})
    total = sum(item["subtotal"] for item in carrito.values()) if carrito else 0
    
    return render(request, "carrito/carrito.html", {
        "carrito": carrito,
        "total": total,
    })


def carrito_agregar(request, producto_id):
    carrito = Carrito(request)
    carrito.agregar(producto_id)
    return redirect("carrito:carrito_ver")


def carrito_eliminar(request, producto_id):
    carrito = Carrito(request)
    carrito.eliminar(producto_id)
    return redirect("carrito:carrito_ver")


def carrito_limpiar(request):
    carrito = Carrito(request)
    carrito.limpiar()
    return redirect("carrito:carrito_ver")


@solo_admin_o_vendedor
def carrito_agregar_por_codigo(request):
    if request.method != "POST":
        return redirect("carrito:carrito_ver")

    codigo = request.POST.get("codigo_barras", "").strip()

    if not codigo:
        messages.error(request, "Debes ingresar un código.")
        return redirect("carrito:carrito_ver")

    try:
        producto = Producto.objects.get(codigo__iexact=codigo, activo=True)
    except Producto.DoesNotExist:
        messages.error(request, "No se encontró un producto con ese código.")
        return redirect("carrito:carrito_ver")

    carrito = Carrito(request)
    carrito.agregar(producto.id)

    messages.success(request, f"{producto.nombre} agregado al carrito.")
    return redirect("carrito:carrito_ver")


@solo_admin_o_vendedor
def procesar_venta(request):
    carrito = request.session.get("carrito", {})

    if not carrito:
        messages.error(request, "El carrito está vacío.")
        return redirect("carrito:carrito_ver")

    # Validar stock
    for id_str, item in carrito.items():
        producto = Producto.objects.get(id=int(id_str))
        if producto.stock_actual < item["cantidad"]:
            messages.error(
                request,
                f"Stock insuficiente para {producto.nombre} (Stock: {producto.stock_actual})"
            )
            return redirect("carrito:carrito_ver")

    # Procesar venta
    for id_str, item in carrito.items():
        producto = Producto.objects.get(id=int(id_str))
        cantidad = item["cantidad"]
        subtotal = item["subtotal"]

        producto.stock_actual -= cantidad
        producto.save()

        Venta.objects.create(
            producto=producto,
            cantidad=cantidad,
            total=subtotal,
            vendido_por=request.user
        )

        MovimientoStock.objects.create(
            producto=producto,
            tipo="SALIDA",
            cantidad=cantidad,
            usuario=request.user
        )

    request.session["carrito"] = {}
    request.session.modified = True

    messages.success(request, "Venta realizada con éxito.")
    return redirect("inventario:productos_lista")


def carrito_sumar(request, producto_id):
    """Incrementa la cantidad de un producto en el carrito"""
    if request.method == 'POST':
        producto = get_object_or_404(Producto, id=producto_id)
        carrito = request.session.get('carrito', {})
        
        if str(producto_id) in carrito:
            cantidad_actual = carrito[str(producto_id)]['cantidad']
            
            if cantidad_actual < producto.stock_actual:
                carrito[str(producto_id)]['cantidad'] += 1
                carrito[str(producto_id)]['subtotal'] = (
                    carrito[str(producto_id)]['cantidad'] * carrito[str(producto_id)]['precio']
                )
                carrito[str(producto_id)]['disponible'] = producto.stock_actual
                messages.success(request, f'Cantidad aumentada: {producto.nombre}')
            else:
                messages.warning(request, f'No hay más stock disponible de {producto.nombre}')
        
        request.session['carrito'] = carrito
        request.session.modified = True
    
    return redirect('carrito:carrito_ver')


def carrito_restar(request, producto_id):
    """Decrementa la cantidad de un producto en el carrito"""
    if request.method == 'POST':
        carrito = request.session.get('carrito', {})
        
        if str(producto_id) in carrito:
            if carrito[str(producto_id)]['cantidad'] > 1:
                carrito[str(producto_id)]['cantidad'] -= 1
                carrito[str(producto_id)]['subtotal'] = (
                    carrito[str(producto_id)]['cantidad'] * 
                    carrito[str(producto_id)]['precio']
                )
                messages.success(request, 'Cantidad reducida')
            else:
                messages.info(request, 'La cantidad mínima es 1. Usa "Quitar" para eliminar el producto.')
        
        request.session['carrito'] = carrito
        request.session.modified = True
    
    return redirect('carrito:carrito_ver')


def carrito_ver(request):
    carrito = request.session.get('carrito', {})
    total = 0
    
    # Actualizar información del carrito con disponibilidad
    for producto_id, item in carrito.items():
        try:
            producto = Producto.objects.get(id=producto_id)
            item['disponible'] = producto.stock_actual
            total += item['subtotal']
        except Producto.DoesNotExist:
            pass
    
    return render(request, "carrito/carrito.html", {
        "carrito": carrito,
        "total": total,
    })

@solo_admin_o_vendedor
def confirmar_venta_local(request):
    if request.method != "POST":
        return redirect("carrito:carrito_detalle")

    carrito = request.session.get("carrito", {})

    if not carrito:
        messages.error(request, "El carrito está vacío")
        return redirect("carrito:carrito_detalle")

    for item in carrito.values():
        Venta.objects.create(
            producto_id=item["producto_id"],
            cantidad=item["cantidad"],
            total=item["subtotal"],
            vendido_por=request.user,
            tipo_venta="LOCAL"
        )

        # Descontar stock
        producto = Producto.objects.get(id=item["producto_id"])
        producto.stock -= item["cantidad"]
        producto.save()

    request.session["carrito"] = {}
    messages.success(request, "Venta en local confirmada correctamente")

    return redirect("carrito:carrito_detalle")
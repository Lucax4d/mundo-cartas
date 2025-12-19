# reservas/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import models
from inventario.models import Producto, Reserva, Venta, MovimientoStock
from inventario.utils import solo_admin_o_vendedor, solo_comprador
from inventario.forms import ReservaForm


@solo_comprador
def reserva_crear_publico(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)

    if request.method == "POST":
        cantidad = int(request.POST.get("cantidad", 1))

        # Validar cantidad
        if cantidad <= 0:
            messages.error(request, "La cantidad debe ser mayor a 0.")
            return redirect("inventario:producto_detalle", producto_id)
        
        # Usar 'stock' en lugar de 'stock_actual'
        stock_disponible = getattr(producto, 'stock_actual', None) or producto.stock
        
        if cantidad > stock_disponible:
            messages.error(request, f"Solo hay {stock_disponible} unidades disponibles.")
            return redirect("inventario:producto_detalle", producto_id)

        # ✅ Crear reserva con datos del usuario
        reserva = Reserva.objects.create(
            producto=producto,
            cantidad=cantidad,
            creado_por=request.user,
            estado=Reserva.PENDIENTE,
            # Guardar nombre y email del usuario
            cliente_nombre=request.user.get_full_name() or request.user.username,
            cliente_email=request.user.email or ''
        )

        messages.success(request, f"Reserva creada correctamente para {producto.nombre}.")
        return redirect("reservas:mis_reservas")

    return render(request, "reservas/reserva_publica_form.html", {
        "producto": producto
    })


@solo_comprador
def mis_reservas(request):
    reservas = (
        Reserva.objects.filter(
            models.Q(creado_por=request.user) |
            models.Q(cliente_email=request.user.email)
        )
        .select_related("producto")
        .order_by("-fecha_reserva")
    )
    
    return render(request, "reservas/mis_reservas.html", {
        "reservas": reservas
    })


@solo_admin_o_vendedor
def reservas_lista(request):
    reservas = Reserva.objects.select_related('producto', 'creado_por').all().order_by("-fecha_reserva")
    return render(request, 'reservas/reservas_lista.html', {'reservas': reservas})


@solo_admin_o_vendedor
def reserva_crear(request):
    if request.method == "POST":
        form = ReservaForm(request.POST)
        if form.is_valid():
            reserva = form.save(commit=False)
            reserva.creado_por = request.user
            reserva.save()
            messages.success(request, "Reserva creada correctamente.")
            return redirect("reservas:reservas_lista")
    else:
        form = ReservaForm()

    return render(request, "reservas/reserva_form.html", {"form": form})


@solo_admin_o_vendedor
def reserva_editar(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk)

    if request.method == "POST":
        form = ReservaForm(request.POST, instance=reserva)
        if form.is_valid():
            form.save()
            messages.success(request, "Reserva actualizada correctamente.")
            return redirect("reservas:reservas_lista")
    else:
        form = ReservaForm(instance=reserva)

    return render(request, "reservas/reserva_form.html", {"form": form})


@solo_admin_o_vendedor
def reserva_confirmar(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk)
    producto = reserva.producto

    if request.method == "POST":
        # Usar el campo de stock correcto
        stock_disponible = getattr(producto, 'stock_actual', None) or producto.stock
        
        if stock_disponible < reserva.cantidad:
            messages.error(request, "No hay stock suficiente para confirmar esta reserva.")
            return redirect('reservas:reservas_lista')

        # Descontar del stock
        if hasattr(producto, 'stock_actual'):
            producto.stock_actual -= reserva.cantidad
        else:
            producto.stock -= reserva.cantidad
        producto.save()

        # Registrar movimiento de stock
        MovimientoStock.objects.create(
            producto=producto,
            tipo="SALIDA",
            cantidad=reserva.cantidad,
            usuario=request.user
        )

        # Registrar venta
        Venta.objects.create(
            producto=producto,
            cantidad=reserva.cantidad,
            total=producto.precio * reserva.cantidad,
            vendido_por=request.user
        )

        # Cambiar estado de la reserva
        reserva.estado = Reserva.CONFIRMADA
        reserva.save()

        messages.success(request, f"Reserva confirmada y venta registrada para {producto.nombre}.")
        return redirect('reservas:reservas_lista')

    return redirect('reservas:reservas_lista')


@solo_admin_o_vendedor
def reserva_cancelar(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk)

    if request.method == "POST":
        reserva.estado = Reserva.CANCELADA
        reserva.save()
        messages.warning(request, f"Reserva de {reserva.producto.nombre} cancelada.")
        return redirect('reservas:reservas_lista')

    return render(request, 'reservas/reserva_confirm_delete.html', {
        'reserva': reserva
    })
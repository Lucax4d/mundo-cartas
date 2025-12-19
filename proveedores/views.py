from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q, F
from django.utils import timezone
from datetime import timedelta
from .models import Proveedor, OrdenCompra, DetalleOrdenCompra, RecepcionMercancia, DetalleRecepcion
from .forms import (ProveedorForm, OrdenCompraForm, 
                    RecepcionMercanciaForm, 
                    FiltroStockBajoForm, GenerarOrdenRapidaForm,
                    get_detalle_orden_formset, get_detalle_recepcion_formset)
from inventario.models import Producto  
from django.db import transaction

@login_required
def dashboard(request):
    """Dashboard principal del módulo de proveedores"""
    # Estadísticas generales
    total_proveedores = Proveedor.objects.filter(activo=True).count()
    ordenes_pendientes = OrdenCompra.objects.filter(estado__in=['enviada', 'confirmada']).count()
    productos_stock_bajo = productos_stock_bajo = Producto.objects.filter(
    stock_actual__lte=F('stock_minimo'),
    activo=True
).count()
    
    # Órdenes recientes
    ordenes_recientes = OrdenCompra.objects.select_related('proveedor').order_by('-fecha_orden')[:5]
    
    # Productos críticos (stock muy bajo)
    productos_criticos = Producto.objects.filter(
    stock_actual__lte=F('stock_minimo'),
    activo=True
)
    
    context = {
        'total_proveedores': total_proveedores,
        'ordenes_pendientes': ordenes_pendientes,
        'productos_stock_bajo': productos_stock_bajo,
        'ordenes_recientes': ordenes_recientes,
        'productos_criticos': productos_criticos,
    }
    return render(request, 'proveedores/dashboard.html', context)


@login_required
def productos_bajo_stock(request):
    """Vista de productos con stock bajo"""
    # Obtener productos con stock bajo o igual al mínimo
    productos = Producto.objects.filter(
    stock_actual__lte=F('stock_minimo'),
    activo=True
)
    
    # Obtener categorías únicas para el filtro
    categorias = Producto.objects.values_list('categoria', flat=True).distinct()
    
    # Aplicar filtros
    form = FiltroStockBajoForm(request.GET)
    if form.is_valid():
        if form.cleaned_data.get('stock_minimo') is not None:
            productos = productos.filter(stock__lte=form.cleaned_data['stock_minimo'])
    
    # Calcular cantidad sugerida de reorden
    for producto in productos:
        cantidad_sugerida = max(
        producto.stock_minimo * 2 - producto.stock_actual,
        producto.stock_minimo
    )

    
    context = {
        'productos': productos,
        'form': form,
        'total_productos': productos.count(),
    }
    return render(request, 'proveedores/stock_bajo.html', context)


@login_required
def crear_orden_compra(request):
    """Crear nueva orden de compra con mínimo 1 producto"""
    DetalleOrdenFormSet = get_detalle_orden_formset(extra=1)
    
    if request.method == 'POST':
        form = OrdenCompraForm(request.POST)
        formset = DetalleOrdenFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            try:
                # Guardar la orden
                orden = form.save(commit=False)
                orden.save()
                
                # Asociar el formset con la orden
                formset.instance = orden
                
                # Guardar los detalles
                detalles = formset.save()
                
                # Calcular totales
                orden.calcular_totales()
                
                messages.success(
                    request, 
                    f'Orden de compra OC-{orden.numero_orden} creada exitosamente con {len(detalles)} producto(s).'
                )
                return redirect('proveedores:detalle_orden', pk=orden.pk)
                
            except Exception as e:
                messages.error(request, f'Error al guardar la orden: {str(e)}')
        else:
            # Mostrar errores específicos
            if form.errors:
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f'{field}: {error}')
            
            if formset.errors:
                for i, form_errors in enumerate(formset.errors):
                    if form_errors:
                        messages.error(request, f'Producto {i+1}: {form_errors}')
            
            if formset.non_form_errors():
                for error in formset.non_form_errors():
                    messages.error(request, error)
    else:
        form = OrdenCompraForm()
        formset = DetalleOrdenFormSet()
    
    context = {
        'form': form,
        'formset': formset,
        'titulo': 'Nueva Orden de Compra',
    }
    return render(request, 'proveedores/orden_compra_form.html', context)


@login_required
def generar_orden_rapida(request):
    """Generar orden de compra rápida desde productos con stock bajo"""
    if request.method == 'POST':
        form = GenerarOrdenRapidaForm(request.POST)
        if form.is_valid():
            proveedor = form.cleaned_data['proveedor']
            fecha_esperada = form.cleaned_data.get('fecha_esperada')
            producto_ids = [int(id) for id in form.cleaned_data.get('productos', '').split(',') if id]
            
            # Crear la orden
            orden = OrdenCompra.objects.create(
                proveedor=proveedor,
                fecha_esperada=fecha_esperada,
                estado='borrador'
            )
            
            # Agregar productos
            productos = Producto.objects.filter(id__in=producto_ids)
            for producto in productos:
                cantidad_sugerida = max(
                producto.stock_minimo * 2 - producto.stock_actual,
                producto.stock_minimo
            )

                DetalleOrdenCompra.objects.create(
                    orden=orden,
                    producto=producto,
                    cantidad=cantidad_sugerida,
                    precio_unitario=producto.precio_compra or producto.precio
                )
            
            orden.calcular_totales()
            messages.success(request, f'Orden rápida OC-{orden.numero_orden} creada. Revisa y ajusta antes de enviar.')
            return redirect('proveedores:editar_orden', pk=orden.pk)
    
    return redirect('proveedores:stock_bajo')


@login_required
def lista_ordenes(request):
    """Lista de todas las órdenes de compra"""
    estado = request.GET.get('estado', '')
    proveedor_id = request.GET.get('proveedor', '')
    
    ordenes = OrdenCompra.objects.select_related('proveedor').order_by('-fecha_orden')
    
    if estado:
        ordenes = ordenes.filter(estado=estado)
    if proveedor_id:
        ordenes = ordenes.filter(proveedor_id=proveedor_id)
    
    proveedores = Proveedor.objects.filter(activo=True)
    
    context = {
        'ordenes': ordenes,
        'proveedores': proveedores,
        'estado_actual': estado,
        'proveedor_actual': proveedor_id,
    }
    return render(request, 'proveedores/lista_ordenes.html', context)


@login_required
def detalle_orden(request, pk):
    """Detalle de una orden de compra"""
    orden = get_object_or_404(OrdenCompra, pk=pk)
    detalles = orden.detalles.select_related('producto').all()
    recepciones = orden.recepciones.all()
    
    context = {
        'orden': orden,
        'detalles': detalles,
        'recepciones': recepciones,
    }
    return render(request, 'proveedores/detalle_orden.html', context)


@login_required
def editar_orden(request, pk):
    """Editar orden de compra"""
    orden = get_object_or_404(OrdenCompra, pk=pk)
    DetalleOrdenFormSet = get_detalle_orden_formset()
    
    if orden.estado not in ['borrador', 'enviada']:
        messages.warning(request, 'No se puede editar una orden en este estado.')
        return redirect('proveedores:detalle_orden', pk=pk)
    
    if request.method == 'POST':
        form = OrdenCompraForm(request.POST, instance=orden)
        formset = DetalleOrdenFormSet(request.POST, instance=orden)
        
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            orden.calcular_totales()
            messages.success(request, 'Orden actualizada exitosamente.')
            return redirect('proveedores:detalle_orden', pk=pk)
    else:
        form = OrdenCompraForm(instance=orden)
        formset = DetalleOrdenFormSet(instance=orden)
    
    context = {
        'form': form,
        'formset': formset,
        'orden': orden,
    }
    return render(request, 'proveedores/orden_compra_form.html', context)


@login_required
def recibir_mercancia(request, orden_id):
    orden = get_object_or_404(OrdenCompra, pk=orden_id)

    if orden.estado not in ['enviada', 'confirmada', 'recibida']:
        messages.warning(
            request,
            'Esta orden no está lista para recibir mercancía.'
        )
        return redirect('proveedores:lista_ordenes')


    if request.method == 'POST':
        form = RecepcionMercanciaForm(request.POST)

        detalles_data = []
        for detalle in orden.detalles.all():
            cantidad = int(request.POST.get(f'cantidad_{detalle.id}', 0))
            en_buen_estado = request.POST.get(
                f'buen_estado_{detalle.id}'
            ) == 'on'
            observaciones = request.POST.get(
                f'observaciones_{detalle.id}', ''
            )

            if cantidad > 0:
                detalles_data.append({
                    'detalle_orden': detalle,
                    'cantidad_recibida': cantidad,
                    'en_buen_estado': en_buen_estado,
                    'observaciones': observaciones
                })

        if form.is_valid():
            with transaction.atomic():
                recepcion = form.save(commit=False)
                recepcion.orden = orden
                recepcion.save()

                # 🔹 Crear detalles SOLO si existen
                for data in detalles_data:
                    DetalleRecepcion.objects.create(
                        recepcion=recepcion,
                        **data
                    )

                # 🔹 Estado SIEMPRE confirmada
                orden.estado = 'confirmada'
                orden.fecha_recepcion = recepcion.fecha_recepcion
                orden.save()

            messages.success(
                request,
                'Recepción registrada correctamente.'
            )
            return redirect(
                'proveedores:detalle_orden',
                pk=orden_id
            )

    else:
        form = RecepcionMercanciaForm(
            initial={'orden': orden}
        )

    detalles = orden.detalles.select_related('producto')

    return render(
        request,
        'proveedores/recibir_mercancia.html',
        {
            'form': form,
            'orden': orden,
            'detalles': detalles,
        }
    )




@login_required
def historial_reabastecimientos(request):
    """Historial de reabastecimientos"""
    dias = int(request.GET.get('dias', 30))
    proveedor_id = request.GET.get('proveedor', '')
    
    fecha_desde = timezone.now() - timedelta(days=dias)
    recepciones = RecepcionMercancia.objects.filter(
        fecha_recepcion__gte=fecha_desde
    ).select_related('orden', 'orden__proveedor').order_by('-fecha_recepcion')
    
    if proveedor_id:
        recepciones = recepciones.filter(orden__proveedor_id=proveedor_id)
    
    # Estadísticas
    total_recepciones = recepciones.count()
    total_productos = DetalleRecepcion.objects.filter(
        recepcion__in=recepciones
    ).aggregate(total=Sum('cantidad_recibida'))['total'] or 0
    
    proveedores = Proveedor.objects.filter(activo=True)
    
    context = {
        'recepciones': recepciones,
        'total_recepciones': total_recepciones,
        'total_productos': total_productos,
        'dias': dias,
        'proveedores': proveedores,
        'proveedor_actual': proveedor_id,
    }
    return render(request, 'proveedores/historial.html', context)


@login_required
def lista_proveedores(request):
    """Lista de proveedores"""
    proveedores = Proveedor.objects.all().order_by('nombre')
    
    # Agregar estadísticas a cada proveedor
    for proveedor in proveedores:
        proveedor.total_ordenes_count = proveedor.total_ordenes()
        proveedor.total_gastado_amount = proveedor.total_gastado()
    
    context = {
        'proveedores': proveedores,
    }
    return render(request, 'proveedores/lista_proveedores.html', context)


@login_required
def crear_proveedor(request):
    """Crear nuevo proveedor"""
    if request.method == 'POST':
        form = ProveedorForm(request.POST)
        if form.is_valid():
            proveedor = form.save()
            messages.success(request, f'Proveedor {proveedor.nombre} creado exitosamente.')
            return redirect('proveedores:lista_proveedores')
    else:
        form = ProveedorForm()
    
    context = {'form': form}
    return render(request, 'proveedores/proveedor_form.html', context)


@login_required
def editar_proveedor(request, pk):
    """Editar proveedor"""
    proveedor = get_object_or_404(Proveedor, pk=pk)
    
    if request.method == 'POST':
        form = ProveedorForm(request.POST, instance=proveedor)
        if form.is_valid():
            form.save()
            messages.success(request, f'Proveedor {proveedor.nombre} actualizado.')
            return redirect('proveedores:lista_proveedores')
    else:
        form = ProveedorForm(instance=proveedor)
    
    context = {'form': form, 'proveedor': proveedor}
    return render(request, 'proveedores/proveedor_form.html', context)
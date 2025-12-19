# stock/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from inventario.models import Producto, Proveedor, MovimientoStock  # ← Desde inventario
from inventario.utils import solo_admin_o_vendedor
from django.shortcuts import render
from proveedores.forms import FiltroStockBajoForm

@solo_admin_o_vendedor
def registrar_entrada(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    proveedores = Proveedor.objects.filter(activo=True)

    if request.method == 'POST':
        cantidad = int(request.POST.get('cantidad', 0))
        proveedor_id = request.POST.get('proveedor')

        if cantidad > 0:
            producto.stock_actual += cantidad
            producto.save()

            proveedor = None
            if proveedor_id:
                proveedor = Proveedor.objects.filter(id=proveedor_id).first()

            MovimientoStock.objects.create(
                producto=producto,
                tipo="ENTRADA",
                cantidad=cantidad,
                usuario=request.user,
                proveedor=proveedor
            )

            messages.success(request, "Entrada registrada correctamente.")

        return redirect('inventario:productos_lista')

    return render(request, 'stock/movimiento_form.html', {
        'producto': producto,
        'tipo': 'entrada',
        'proveedores': proveedores,
    })

@solo_admin_o_vendedor
def registrar_salida(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)

    if request.method == 'POST':
        cantidad = int(request.POST.get('cantidad', 0))

        if 0 < cantidad <= producto.stock_actual:
            producto.stock_actual -= cantidad
            producto.save()

            MovimientoStock.objects.create(
                producto=producto,
                tipo="SALIDA",
                cantidad=cantidad,
                usuario=request.user
            )

            messages.success(request, "Salida registrada correctamente.")
        else:
            messages.error(request, "Cantidad inválida o insuficiente.")

        return redirect('inventario:productos_lista')

    return render(request, 'stock/movimiento_form.html', {
        'producto': producto,
        'tipo': 'salida'
    })

@solo_admin_o_vendedor
def historial_movimientos(request):
    movimientos = MovimientoStock.objects.select_related(
        'producto', 'usuario', 'proveedor'
    ).order_by('-fecha')[:50]
    
    return render(request, 'stock/historial.html', {
        'movimientos': movimientos
    })


@solo_admin_o_vendedor
def productos_bajo_stock(request):
    # Obtener TODOS los productos activos
    productos = Producto.objects.select_related(
        'categoria', 
        'subcategoria', 
        'proveedor'
    ).filter(activo=True)
    
    # Inicializar el formulario
    form = FiltroStockBajoForm(request.GET or None)
    
    # Aplicar filtros
    if form.is_valid():
        categoria = form.cleaned_data.get('categoria')
        proveedor = form.cleaned_data.get('proveedor')
        
        if categoria:
            productos = productos.filter(categoria=categoria)
        
        if proveedor:
            productos = productos.filter(proveedor=proveedor)
    
    # Filtrar manualmente productos con stock bajo y agregar datos calculados
    productos_bajo_stock = []
    
    for producto in productos:
        # Determinar qué campo de stock usar (prioridad: stock_actual > stock)
        stock_real = getattr(producto, 'stock_actual', None) or getattr(producto, 'stock', 0)
        stock_minimo = producto.stock_minimo
        
        # Solo incluir productos donde stock <= stock_minimo
        if stock_real <= stock_minimo:
            # Calcular diferencia y cantidad sugerida
            diferencia = stock_minimo - stock_real
            cantidad_sugerida = max(diferencia * 2, diferencia) if diferencia > 0 else 0
            
            # Agregar atributos dinámicos al producto
            producto.stock = stock_real  # Normalizar para el template
            producto.cantidad_sugerida = cantidad_sugerida
            producto.diferencia = diferencia
            
            productos_bajo_stock.append(producto)
    
    # Ordenar por stock ascendente (más críticos primero)
    productos_bajo_stock.sort(key=lambda p: p.stock)
    
    context = {
        'productos': productos_bajo_stock,
        'total_productos': len(productos_bajo_stock),
        'form': form,
    }
    
    return render(request, 'proveedores/stock_bajo.html', context)
from datetime import date
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import models
from django.db.models import Sum, Count, F, Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from inventario.utils import generar_alertas_stock



from .carrito import Carrito
from .forms import (
    ProductoForm,
    ReservaForm,
    CategoriaForm,
    SubcategoriaForm,
)
from .models import (
    Producto,
    MovimientoStock,
    Reserva,
    Venta,
    Alerta,
    Categoria,
    Subcategoria,
    Banner,
    Proveedor,
)
from .utils import solo_admin_o_vendedor, solo_comprador


# ==========================================================
# 🔐 PANEL INTERNO (ADMIN / VENDEDOR)
# ==========================================================

@solo_admin_o_vendedor
def dashboard(request):
    """Dashboard principal con métricas del sistema"""

    from django.utils import timezone
    from django.db.models import Sum, F
    from datetime import timedelta

    from inventario.models import Producto, Reserva, Alerta
    from inventario.utils import generar_alertas_stock
    from stock.models import MovimientoStock
    from proveedores.models import OrdenCompra

    # 🔥 GENERAR ALERTAS ANTES DE CONSULTARLAS
    generar_alertas_stock()

    # Fecha actual
    ahora = timezone.now()

    # ==========================
    # VENTAS ÚLTIMAS 24 HORAS
    # ==========================
    try:
        hace_24h = ahora - timedelta(hours=24)

        movimientos_24h = MovimientoStock.objects.filter(
            tipo='SALIDA',
            fecha__gte=hace_24h
        ).select_related('producto')

        total_ventas_hoy = sum(
            m.producto.precio * m.cantidad for m in movimientos_24h
        )
    except Exception as e:
        print(f"❌ Error ventas 24h: {e}")
        total_ventas_hoy = 0

    # ==========================
    # MÉTRICAS GENERALES
    # ==========================
    total_productos = Producto.objects.filter(activo=True).count()

    reservas_pendientes = Reserva.objects.filter(
        estado=Reserva.PENDIENTE
    ).count()

    ultimos_movimientos = MovimientoStock.objects.select_related(
        'producto', 'producto__proveedor'
    ).order_by('-fecha')[:15]

    # ==========================
    # ALERTAS
    # ==========================
    alertas_stock = Alerta.objects.filter(
        resuelta=False
    ).select_related('producto').order_by('-fecha_creacion')[:5]

    productos_bajo_stock = Producto.objects.filter(
        stock_actual__lt=F('stock_minimo'),
        activo=True
    ).count()

    

    # ==========================
    # ÓRDENES DE COMPRA
    # ==========================
    ordenes_pendientes = OrdenCompra.objects.filter(
        estado__in=['enviada', 'confirmada']
    ).count()

    # ==========================
    # ENTRADAS DEL MES
    # ==========================
    inicio_mes = ahora.replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    )

    entradas_mes = MovimientoStock.objects.filter(
        tipo='ENTRADA',
        fecha__gte=inicio_mes
    ).aggregate(total=Sum('cantidad'))['total'] or 0

    # ==========================
    # CONTEXTO
    # ==========================
    context = {
        'total_productos': total_productos,
        'total_ventas_hoy': total_ventas_hoy,
        'reservas_pendientes': reservas_pendientes,
        'ultimos_movimientos': ultimos_movimientos,
        'alertas_stock': alertas_stock,
        'productos_bajo_stock': productos_bajo_stock,
        'ordenes_pendientes': ordenes_pendientes,
        'entradas_mes': entradas_mes,
    }

    return render(request, 'inventario/dashboard.html', context)



# ==========================================================
# 📦 PRODUCTOS
# ==========================================================

@solo_admin_o_vendedor
def producto_lista(request):
    buscar = request.GET.get("buscar", "")
    categoria_id = request.GET.get("categoria", "")

    productos = Producto.objects.select_related('categoria', 'subcategoria', 'proveedor')

    if buscar:
        productos = productos.filter(
            Q(nombre__icontains=buscar) |
            Q(descripcion__icontains=buscar) |
            Q(codigo__icontains=buscar)
        )

    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)

    categorias = Categoria.objects.all()

    return render(request, 'inventario/productos_lista.html', {
        'productos': productos,
        'categorias': categorias,
        'buscar': buscar,
        'categoria_seleccionada': categoria_id,
    })

@solo_admin_o_vendedor
def categorias_lista(request):
    categorias = Categoria.objects.all()
    return render(request, 'inventario/categorias_lista.html', {
        'categorias': categorias
    })

@solo_admin_o_vendedor
def subcategorias_lista(request):
    subcategorias = Subcategoria.objects.all()
    return render(request, 'inventario/template/inventario/subcategorias_lista.html', {
        'subcategorias': subcategorias
    })

@solo_admin_o_vendedor
def producto_crear(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            producto = form.save()
            messages.success(request, f"Producto '{producto.nombre}' creado correctamente.")
            return redirect('inventario:productos_lista')
    else:
        form = ProductoForm()

    return render(request, 'inventario/producto_form.html', {'form': form})


@solo_admin_o_vendedor
def producto_editar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, "Producto actualizado correctamente.")
            return redirect('inventario:productos_lista')
    else:
        form = ProductoForm(instance=producto)

    return render(request, 'inventario/producto_form.html', {'form': form, 'producto': producto})


@solo_admin_o_vendedor
def producto_eliminar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
        try:
            producto.delete()
            messages.success(request, "Producto eliminado correctamente.")
        except ProtectedError:
            messages.error(
                request,
                "⚠ No se puede eliminar este producto porque tiene ventas registradas. "
                "Por seguridad del historial, no puede ser borrado."
            )
        return redirect('inventario:productos_lista')

    return render(request, 'inventario/producto_confirm_delete.html', {'producto': producto})


@solo_admin_o_vendedor
def producto_detalle(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)

    if request.method == "POST":
        cantidad = int(request.POST.get("cantidad", 1))

        if cantidad <= 0:
            messages.error(request, "La cantidad debe ser mayor a 0.")
            return redirect("inventario:producto_detalle", producto_id=producto.id)

        if producto.stock_actual < cantidad:
            messages.error(request, "No hay suficiente stock disponible.")
            return redirect("inventario:producto_detalle", producto_id=producto.id)

        # Descontar stock y registrar venta rápida
        producto.stock_actual -= cantidad
        producto.save()

        MovimientoStock.objects.create(
            producto=producto,
            tipo="SALIDA",
            cantidad=cantidad,
            usuario=request.user
        )

        Venta.objects.create(
            producto=producto,
            cantidad=cantidad,
            total=producto.precio * cantidad,
            vendido_por=request.user
        )

        messages.success(request, f"Venta registrada correctamente ({cantidad}x {producto.nombre}).")
        return redirect("inventario:producto_detalle", producto_id=producto.id)

    return render(request, "inventario/producto_detalle.html", {"producto": producto})


# ==========================================================
# 💲 MOVIMIENTOS (ENTRADA / SALIDA)
# ==========================================================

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

    return render(request, 'inventario/movimiento_form.html', {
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

            Venta.objects.create(
                producto=producto,
                cantidad=cantidad,
                total=producto.precio * cantidad,
                vendido_por=request.user
            )

            messages.success(request, "Venta registrada correctamente.")
        else:
            messages.error(request, "Cantidad inválida o insuficiente.")

        return redirect('inventario:productos_lista')

    return render(request, 'inventario/movimiento_form.html', {
        'producto': producto,
        'tipo': 'salida'
    })


# ==========================================================
# 📌 RESERVAS
# ==========================================================

@solo_comprador
def reserva_crear_publico(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)

    if request.method == "POST":
        cantidad = int(request.POST.get("cantidad", 1))

        if cantidad <= 0 or cantidad > producto.stock_actual:
            messages.error(request, "Cantidad inválida o sin stock.")
            return redirect("inventario:producto_detalle", producto_id)

        reserva = Reserva.objects.create(
            producto=producto,
            cantidad=cantidad,
            creado_por=request.user,
            estado=Reserva.PENDIENTE,
        )

        messages.success(request, "Reserva creada correctamente.")
        return redirect("inventario:mis_reservas_cliente")

    return render(request, "inventario/reserva_publica_form.html", {
        "producto": producto
    })


@solo_comprador
def mis_reservas(request):
    reservas = Reserva.objects.filter(creado_por=request.user)
    return render(request, "inventario/mis_reservas.html", {"reservas": reservas})

@solo_comprador
def cliente_dashboard(request):
    """
    Panel para el cliente/comprador:
    - Resumen de sus reservas
    - Últimas reservas
    - Recomendados según productos destacados
    - Acceso rápido al catálogo
    """
    user = request.user

    # Todas las reservas de este cliente (por usuario o por correo)
    reservas_qs = (
        Reserva.objects.filter(
            models.Q(creado_por=user) |
            models.Q(cliente_email=user.email)
        )
        .select_related("producto", "producto__categoria")
        .order_by("-fecha_reserva")
    )

    # Resumen simple
    reservas_totales = reservas_qs.count()
    reservas_pendientes = reservas_qs.filter(estado=Reserva.PENDIENTE).count()
    reservas_confirmadas = reservas_qs.filter(estado=Reserva.CONFIRMADA).count()

    # Últimas 5 reservas
    ultimas_reservas = reservas_qs[:5]

    # Recomendados: productos destacados activos
    recomendados = Producto.objects.filter(destacado=True, activo=True)[:8]

    # Catálogo básico: todos los productos activos
    catalogo = Producto.objects.filter(activo=True).select_related("categoria")

    context = {
        "reservas_totales": reservas_totales,
        "reservas_pendientes": reservas_pendientes,
        "reservas_confirmadas": reservas_confirmadas,
        "ultimas_reservas": ultimas_reservas,
        "recomendados": recomendados,
        "catalogo": catalogo,
    }

    return render(request, "inventario/cliente_dashboard.html", context)



@solo_admin_o_vendedor
def reserva_crear(request):
    if request.method == "POST":
        form = ReservaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Reserva creada correctamente.")
            return redirect("inventario:reservas_lista")
    else:
        form = ReservaForm()

    return render(request, "inventario/reserva_form.html", {"form": form})


@solo_admin_o_vendedor
def reservas_lista(request):
    reservas = Reserva.objects.select_related('producto').all().order_by("-fecha_reserva")
    return render(request, 'inventario/reservas_lista.html', {'reservas': reservas})


@solo_admin_o_vendedor
def reserva_editar(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk)

    if request.method == "POST":
        form = ReservaForm(request.POST, instance=reserva)
        if form.is_valid():
            form.save()
            messages.success(request, "Reserva actualizada correctamente.")
            return redirect("inventario:reservas_lista")
    else:
        form = ReservaForm(instance=reserva)

    return render(request, "inventario/reserva_form.html", {"form": form})


@solo_admin_o_vendedor
def reserva_confirmar(request, pk):
    """
    Confirma una reserva: descuenta stock, registra movimiento y venta.
    Se llama por POST desde el listado de reservas.
    """
    reserva = get_object_or_404(Reserva, pk=pk)
    producto = reserva.producto

    if request.method == "POST":
        if producto.stock_actual < reserva.cantidad:
            messages.error(request, "No hay stock suficiente para confirmar esta reserva.")
            return redirect('inventario:reservas_lista')

        # Descontar stock
        producto.stock_actual -= reserva.cantidad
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

        reserva.estado = Reserva.CONFIRMADA
        reserva.save()

        messages.success(request, "Reserva confirmada y venta registrada.")
        return redirect('inventario:reservas_lista')

    # Si alguien entra por GET, lo mandamos de vuelta a la lista
    return redirect('inventario:reservas_lista')


@solo_admin_o_vendedor
def reserva_cancelar(request, pk):
    """
    Cancela una reserva (estado CANCELADA).
    GET → muestra plantilla de confirmación.
    POST → cambia estado y vuelve a la lista.
    """
    reserva = get_object_or_404(Reserva, pk=pk)

    if request.method == "POST":
        reserva.estado = Reserva.CANCELADA
        reserva.save()
        messages.warning(request, "Reserva cancelada.")
        return redirect('inventario:reservas_lista')

    return render(request, 'inventario/reserva_confirm_delete.html', {
        'reserva': reserva
    })



@solo_admin_o_vendedor
def estadisticas(request):
    from django.db.models import Sum, Count, F, Q
    
    # Productos activos
    total_productos = Producto.objects.filter(activo=True).count()
    
    # CORRECCIÓN: Total de TODAS las reservas (no solo pendientes/confirmadas)
    total_reservas = Reserva.objects.count()
    
    # Total de ventas registradas
    total_ventas = Venta.objects.count()

    # Productos con riesgo de stock (stock actual menor o igual al mínimo)
    productos_bajo_stock = Producto.objects.filter(
        stock_actual__lte=F('stock_minimo'),
        activo=True
    ).count()

    # Productos destacados
    total_destacados = Producto.objects.filter(
        destacado=True,
        activo=True
    ).count()

    # Top 10 productos más vendidos
    ventas_por_producto = (
        Venta.objects
        .values('producto__nombre')
        .annotate(total_cantidad=Sum('cantidad'))
        .order_by('-total_cantidad')[:10]
    )

    nombres_productos = [v['producto__nombre'] for v in ventas_por_producto]
    cantidades_vendidas = [v['total_cantidad'] for v in ventas_por_producto]

    # Estados de reservas
    reservas_estados = (
        Reserva.objects
        .values('estado')
        .annotate(total=Count('id'))
        .order_by('estado')
    )

    estados_reservas = [r['estado'] for r in reservas_estados]
    conteos_reservas = [r['total'] for r in reservas_estados]

    # Productos destacados con cálculos simples en Python
    productos_destacados_query = Producto.objects.filter(
        destacado=True,
        activo=True
    ).select_related('categoria')
    
    # Agregar atributos calculados
    productos_destacados = []
    for p in productos_destacados_query:
        p.sin_stock = (p.stock_actual == 0)
        p.stock_bajo = (0 < p.stock_actual <= p.stock_minimo)
        productos_destacados.append(p)

    return render(request, 'inventario/estadisticas.html', {
        "total_productos": total_productos,
        "total_reservas": total_reservas,
        "total_ventas": total_ventas,
        "productos_bajo_stock": productos_bajo_stock,
        "total_destacados": total_destacados,
        "nombres_productos": nombres_productos,
        "cantidades_vendidas": cantidades_vendidas,
        "estados_reservas": estados_reservas,
        "conteos_reservas": conteos_reservas,
        "productos_destacados": productos_destacados,
    })

@solo_admin_o_vendedor
def alertas_lista(request):
    from inventario.models import Alerta
    alertas = Alerta.objects.all().order_by('-fecha_creacion')
    return render(request, 'inventario/alertas_lista.html', {
        'alertas': alertas
    })

# ==========================================================
# ⭐ CATÁLOGO INTERNO
# ==========================================================

@solo_admin_o_vendedor
def catalogo_interno(request):
    productos = Producto.objects.all().select_related('categoria')
    destacados = Producto.objects.filter(destacado=True)

    return render(request, 'inventario/productos_panel.html', {
        'productos': productos,
        'destacados': destacados,
    })


# ==========================================================
# 🌐 VISTAS PÚBLICAS (LANDING + CATÁLOGO + RESERVAS CLIENTE)
# ==========================================================

def landing(request):
    """
    Página principal pública de Mundo Cartas.
    Muestra banners activos y productos destacados.
    """
    banners = Banner.objects.filter(activo=True).order_by("orden")
    productos_destacados = Producto.objects.filter(destacado=True, activo=True)

    return render(request, "landing.html", {
        "banners": banners,
        "productos_destacados": productos_destacados,
    })


def productos_public(request):
    """
    Catálogo público:
    - Navegable por cualquier usuario.
    - Búsqueda por nombre.
    - Filtro por categoría.
    - Botones:
        * Admin/Vendedor: Vender (lleva al detalle interno).
        * Cliente logueado: Reservar (trabajado como RESERVA, no pedido).
        * Anónimo: Crear cuenta para reservar.
    """
    productos = Producto.objects.all().select_related("categoria")
    categorias = Categoria.objects.all()

    # 🔎 Filtros seguros
    buscar = request.GET.get("buscar", "").strip()
    categoria_id = request.GET.get("categoria", "").strip()

    if buscar:
        productos = productos.filter(nombre__icontains=buscar)

    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)

    return render(request, "inventario/productos_public.html", {
        "productos": productos,
        "categorias": categorias,
        "buscar": buscar,
        "categoria_seleccionada": categoria_id,
    })


def reserva_publica(request, producto_id):
    """
    Formulario público de reserva básica (nombre, correo, cantidad).
    **OJO**: Esta vista es opcional si quieres reservas sin login;
    en el catálogo estamos usando la versión para comprador logueado.
    """
    producto = get_object_or_404(Producto, id=producto_id)

    class ReservaPublicaForm(forms.Form):
        nombre = forms.CharField(max_length=100)
        correo = forms.EmailField()
        cantidad = forms.IntegerField(min_value=1)

    if request.method == "POST":
        form = ReservaPublicaForm(request.POST)
        if form.is_valid():
            datos = form.cleaned_data
            Reserva.objects.create(
                producto=producto,
                cliente_nombre=datos["nombre"],
                cliente_email=datos["correo"],
                cantidad=datos["cantidad"],
                estado=Reserva.PENDIENTE,
            )
            messages.success(request, "Reserva creada correctamente.")
            return redirect("inventario:productos_public")
    else:
        form = ReservaPublicaForm()

    return render(request, "inventario/reserva_publica.html", {
        "form": form,
        "producto": producto,
    })


@login_required
def mis_reservas_cliente(request):
    """
    Historial de reservas del cliente logueado.
    Trabajamos TODO como RESERVA (no 'pedido').
    Se consideran:
    - Reservas creadas por el usuario (creado_por).
    - Reservas con cliente_email igual al email del usuario.
    """
    reservas = (
        Reserva.objects.filter(
            models.Q(creado_por=request.user) |
            models.Q(cliente_email=request.user.email)
        )
        .select_related("producto")
        .order_by("-fecha_reserva")
    )

    return render(request, "inventario/mis_reservas_cliente.html", {
        "reservas": reservas,
    })


def nosotros(request):
    """Página estática simple de información de la tienda."""
    return render(request, "nosotros.html")



# ==========================================================
# 🛒 CARRITO (VENTA INTERNA + CÓDIGO DE BARRAS)
# ==========================================================

from .carrito import Carrito   # Asegúrate de tener esta import
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

def carrito_ver(request):
    carrito = request.session.get("carrito", {})

    # Si el carrito está vacío, total = 0
    total = sum(item["subtotal"] for item in carrito.values()) if carrito else 0

    return render(request, "inventario/carrito.html", {
        "carrito": carrito,
        "total": total,
    })


def carrito_agregar(request, producto_id):
    carrito = Carrito(request)
    carrito.agregar(producto_id)
    return redirect("inventario:carrito_ver")


def carrito_eliminar(request, producto_id):
    carrito = Carrito(request)
    carrito.eliminar(producto_id)
    return redirect("inventario:carrito_ver")


def carrito_limpiar(request):
    carrito = Carrito(request)
    carrito.limpiar()
    return redirect("inventario:carrito_ver")


def carrito_agregar_por_codigo(request):
    """
    Permite agregar productos al carrito escribiendo/escaneando el código.
    Aquí se engancha la cámara (JS) para leer códigos de barra.
    """
    if request.method != "POST":
        return redirect("inventario:carrito_ver")

    codigo = request.POST.get("codigo_barras", "").strip()

    if not codigo:
        messages.error(request, "Debes ingresar un código.")
        return redirect("inventario:carrito_ver")

    try:
        producto = Producto.objects.get(codigo__iexact=codigo, activo=True)
    except Producto.DoesNotExist:
        messages.error(request, "No se encontró un producto con ese código.")
        return redirect("inventario:carrito_ver")

    carrito = Carrito(request)
    carrito.agregar(producto.id)

    messages.success(request, f"{producto.nombre} agregado al carrito.")
    return redirect("inventario:carrito_ver")


def procesar_venta(request):
    carrito = request.session.get("carrito", {})

    if not carrito:
        messages.error(request, "El carrito está vacío.")
        return redirect("inventario:carrito_ver")

    # Validar stock
    for id_str, item in carrito.items():
        producto = Producto.objects.get(id=int(id_str))
        if producto.stock_actual < item["cantidad"]:
            messages.error(
                request,
                f"Stock insuficiente para {producto.nombre} (Stock: {producto.stock_actual})"
            )
            return redirect("inventario:carrito_ver")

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


# ==========================================================
# 📂 CATEGORÍAS Y SUBCATEGORÍAS - CREAR
# ==========================================================

@solo_admin_o_vendedor
def categoria_crear(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            categoria = form.save()
            messages.success(request, f"Categoría '{categoria.nombre}' creada correctamente.")
            return redirect('inventario:categorias_lista')
    else:
        form = CategoriaForm()

    return render(request, 'inventario/categoria_form.html', {'form': form})


@solo_admin_o_vendedor
def subcategoria_lista(request):
    subcategorias = Subcategoria.objects.select_related('categoria').all()
    return render(request, 'inventario/subcategorias_lista.html', {
        'subcategorias': subcategorias
    })


@solo_admin_o_vendedor
def subcategoria_crear(request):
    if request.method == 'POST':
        form = SubcategoriaForm(request.POST)
        if form.is_valid():
            subcategoria = form.save()
            messages.success(request, f"Subcategoría '{subcategoria.nombre}' creada correctamente.")
            return redirect('inventario:subcategoria_lista')  # ✅ Cambiado aquí
    else:
        form = SubcategoriaForm()

    return render(request, 'inventario/subcategoria_form.html', {'form': form})

@solo_admin_o_vendedor
def alertas_sistema(request):
    from inventario.models import Alerta
    from inventario.utils import generar_alertas_stock

    generar_alertas_stock()

    alertas = Alerta.objects.filter(
        resuelta=False
    ).select_related('producto').order_by('-fecha_creacion')

    return render(request, 'inventario/alertas.html', {
        'alertas': alertas
    })


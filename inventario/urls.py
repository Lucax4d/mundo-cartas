from django.urls import path
from . import views

app_name = 'inventario'

urlpatterns = [
    # Público
    path('', views.landing, name='landing'),
    path('productos/', views.productos_public, name='productos_public'),

    # Panel interno (admin / vendedor)
    path('dashboard/', views.dashboard, name='dashboard'),
    path('productos-gestion/', views.producto_lista, name='productos_lista'),
    path('productos/nuevo/', views.producto_crear, name='producto_crear'),
    path('productos/<int:pk>/editar/', views.producto_editar, name='producto_editar'),
    path('productos/<int:pk>/eliminar/', views.producto_eliminar, name='producto_eliminar'),

    # Movimientos de stock
    path('movimientos/entrada/<int:producto_id>/', views.registrar_entrada, name='registrar_entrada'),
    path('movimientos/salida/<int:producto_id>/', views.registrar_salida, name='registrar_salida'),

    # ==================================================
    # 📌 RESERVAS (PANEL INTERNO)
    # ==================================================
    path('reservas/', views.reservas_lista, name='reservas_lista'),
    path('reservas/nueva/', views.reserva_crear, name='reserva_crear'),
    path('reservas/<int:pk>/editar/', views.reserva_editar, name='reserva_editar'),

     # Dashboard del cliente/comprador
    path('cliente/dashboard/', views.cliente_dashboard, name='cliente_dashboard'),


    # Confirmar (POST)
    path('reservas/<int:pk>/confirmar/', views.reserva_confirmar, name='reserva_confirmar'),

    # Cancelar (GET para confirmar y POST para ejecutar)
    path('reservas/<int:pk>/cancelar/', views.reserva_cancelar, name='reserva_cancelar'),

    # ==================================================
    # 📌 RESERVAS DEL CLIENTE (HISTORIAL)
    # ==================================================
    path('mis-reservas/', views.mis_reservas_cliente, name='mis_reservas_cliente'),

    # (opcional) Reserva pública sin login
    path('reservar/<int:producto_id>/', views.reserva_crear_publico, name='reserva_crear_publico'),

    # ==================================================
    # 📊 ESTADÍSTICAS Y ALERTAS
    # ==================================================
    path('estadisticas/', views.estadisticas, name='estadisticas'),
    path('alertas/', views.alertas_lista, name='alertas_lista'),

    # Detalle producto interno
    path('producto/<int:producto_id>/', views.producto_detalle, name='producto_detalle'),

    # Catálogo interno para ventas
    path('catalogo-interno/', views.catalogo_interno, name='catalogo_interno'),

    # ==================================================
    # 📂 CATEGORÍAS Y SUBCATEGORÍAS
    # ==================================================
    path('categorias/', views.categorias_lista, name='categorias_lista'),
    path('categorias/nueva/', views.categoria_crear, name='categoria_crear'),

    path('subcategorias/', views.subcategoria_lista, name='subcategoria_lista'),
    path('subcategorias/nueva/', views.subcategoria_crear, name='subcategoria_crear'),

]

# proveedores/urls.py
from django.urls import path
from . import views

app_name = 'proveedores'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Proveedores
    path('lista/', views.lista_proveedores, name='lista_proveedores'),
    path('crear/', views.crear_proveedor, name='crear_proveedor'),
    path('editar/<int:pk>/', views.editar_proveedor, name='editar_proveedor'),
    
    # Órdenes de Compra
    path('ordenes/', views.lista_ordenes, name='lista_ordenes'),
    path('ordenes/crear/', views.crear_orden_compra, name='crear_orden_compra'),
    path('ordenes/<int:pk>/', views.detalle_orden, name='detalle_orden'),
    path('ordenes/<int:pk>/editar/', views.editar_orden, name='editar_orden'),
    
    # Stock y reabastecimiento
    path('stock-bajo/', views.productos_bajo_stock, name='stock_bajo'),
    path('orden-rapida/', views.generar_orden_rapida, name='generar_orden_rapida'),
    
    # Recepción de mercancía
    path('ordenes/<int:orden_id>/recibir/', views.recibir_mercancia, name='recibir_mercancia'),
    path('historial/', views.historial_reabastecimientos, name='historial_reabastecimientos'),
]
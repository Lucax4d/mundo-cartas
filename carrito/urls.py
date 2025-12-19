from django.urls import path
from . import views

app_name = 'carrito'

urlpatterns = [
    path('', views.carrito_ver, name='carrito_ver'),
    path('agregar/<int:producto_id>/', views.carrito_agregar, name='carrito_agregar'),
    path('agregar-codigo/', views.carrito_agregar_por_codigo, name='carrito_agregar_por_codigo'),
    path('eliminar/<int:producto_id>/', views.carrito_eliminar, name='carrito_eliminar'),
    path('limpiar/', views.carrito_limpiar, name='carrito_limpiar'),
    path('procesar/', views.procesar_venta, name='procesar_venta'),
    
    # NUEVAS RUTAS - Agregar estas líneas
    path('sumar/<int:producto_id>/', views.carrito_sumar, name='carrito_sumar'),
    path('restar/<int:producto_id>/', views.carrito_restar, name='carrito_restar'),
]
# stock/urls.py
from django.urls import path
from . import views

app_name = 'stock'

urlpatterns = [
    path('entrada/<int:producto_id>/', views.registrar_entrada, name='registrar_entrada'),
    path('salida/<int:producto_id>/', views.registrar_salida, name='registrar_salida'),
    path('historial/', views.historial_movimientos, name='historial_movimientos'),
     path('bajo-stock/', views.productos_bajo_stock, name='productos_bajo_stock'),
]
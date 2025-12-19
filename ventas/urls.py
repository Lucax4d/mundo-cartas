# ventas/urls.py
from django.urls import path
from . import views

app_name = 'ventas'

urlpatterns = [
    path('', views.ventas_lista, name='ventas_lista'),
    path('<int:movimiento_id>/', views.venta_detalle, name='venta_detalle'),
]

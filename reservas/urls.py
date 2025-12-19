# reservas/urls.py
from django.urls import path
from . import views

app_name = 'reservas'

urlpatterns = [
    path('', views.reservas_lista, name='reservas_lista'),
    path('nueva/', views.reserva_crear, name='reserva_crear'),
    path('<int:pk>/editar/', views.reserva_editar, name='reserva_editar'),
    path('<int:pk>/confirmar/', views.reserva_confirmar, name='reserva_confirmar'),
    path('<int:pk>/cancelar/', views.reserva_cancelar, name='reserva_cancelar'),
    path('crear/<int:producto_id>/', views.reserva_crear_publico, name='reserva_crear_publico'),
    path('mis-reservas/', views.mis_reservas, name='mis_reservas'),
]
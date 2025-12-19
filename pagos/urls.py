from django.urls import path
from . import views

app_name = 'pagos'

urlpatterns = [
    # Iniciar pago
    path('webpay/iniciar/', views.iniciar_pago_webpay, name='iniciar_pago_webpay'),
    
    # Retorno de Webpay
    path('webpay/retorno/', views.retorno_webpay, name='retorno_webpay'),
    
    # Confirmación
    path('confirmacion/<int:transaccion_id>/', views.confirmacion_pago, name='confirmacion_pago'),
    
    # Webhook (opcional)
    path('webpay/webhook/', views.webhook_webpay, name='webhook_webpay'),
    
    # Admin
    path('admin/transacciones/', views.dashboard_transacciones, name='dashboard_transacciones'),
]
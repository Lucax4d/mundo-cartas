# pagos/models.py
from django.db import models
from django.conf import settings  # ✅ Usar esto
from carrito.models import Pedido

class TransaccionWebpay(models.Model):
    """Modelo para guardar transacciones de Webpay"""
    ESTADOS = [
        ('iniciada', 'Iniciada'),
        ('aprobada', 'Aprobada'),
        ('rechazada', 'Rechazada'),
        ('anulada', 'Anulada'),
        ('fallida', 'Fallida'),
    ]
    
    # Relaciones
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,  # ✅ Cambiado de User a settings.AUTH_USER_MODEL
        on_delete=models.CASCADE,
        related_name='transacciones_webpay'
    )
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='transacciones',
        null=True,
        blank=True
    )
    
    # Datos de Webpay
    buy_order = models.CharField(max_length=255, unique=True)
    session_id = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Respuesta de Webpay
    token = models.CharField(max_length=255, blank=True)
    response_code = models.IntegerField(null=True, blank=True)
    authorization_code = models.CharField(max_length=50, blank=True)
    transaction_date = models.DateTimeField(null=True, blank=True)
    
    # Datos de la tarjeta (últimos 4 dígitos)
    card_number = models.CharField(max_length=19, blank=True)
    
    # Estado y timestamps
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='iniciada'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    # Información adicional
    notas = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Transacción Webpay'
        verbose_name_plural = 'Transacciones Webpay'
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"Transacción {self.buy_order} - {self.get_estado_display()}"
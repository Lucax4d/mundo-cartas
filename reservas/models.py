# reservas/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from inventario.models import Producto

Usuario = settings.AUTH_USER_MODEL

def default_fecha_vencimiento():
    return timezone.now().date() + timedelta(days=7)

class Reserva(models.Model):
    PENDIENTE = 'PENDIENTE'
    CONFIRMADA = 'CONFIRMADA'
    CANCELADA = 'CANCELADA'

    ESTADOS = [
        (PENDIENTE, 'Pendiente'),
        (CONFIRMADA, 'Confirmada'),
        (CANCELADA, 'Cancelada'),
    ]

    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='reservas_productos')
    cliente_nombre = models.CharField(max_length=150)
    cliente_email = models.EmailField(blank=True)
    cantidad = models.PositiveIntegerField()
    fecha_reserva = models.DateField(default=timezone.now)
    fecha_vencimiento = models.DateField(default=default_fecha_vencimiento)
    estado = models.CharField(max_length=20, choices=ESTADOS, default=PENDIENTE)
    creado_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='reservas_creado_por_set')

    def __str__(self):
        return f"Reserva de {self.producto.nombre} para {self.cliente_nombre}"

    class Meta:
        db_table = 'inventario_reserva'
        managed = False
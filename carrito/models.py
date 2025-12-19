from django.db import models
from django.conf import settings

class Pedido(models.Model):
    """Modelo para gestionar pedidos de usuarios"""
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('pagado', 'Pagado'),
        ('enviado', 'Enviado'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]
    
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='pedidos'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='pendiente'
    )
    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    
    # Datos de envío
    direccion_envio = models.CharField(max_length=255, blank=True)
    ciudad = models.CharField(max_length=100, blank=True)
    region = models.CharField(max_length=100, blank=True)
    codigo_postal = models.CharField(max_length=20, blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    
    # Notas adicionales
    notas = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"Pedido #{self.id} - {self.usuario.username} - {self.get_estado_display()}"
    
    def calcular_total(self):
        """Calcula el total del pedido sumando todos los items"""
        total = sum(item.subtotal() for item in self.items.all())
        self.total = total
        self.save()
        return total


class ItemPedido(models.Model):
    """Modelo para items individuales dentro de un pedido"""
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='items'
    )
    # Guardamos los datos del producto en el momento de la compra
    nombre_producto = models.CharField(max_length=255)
    descripcion_producto = models.TextField(blank=True)
    cantidad = models.PositiveIntegerField(default=1)
    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    
    # Opcional: referencia al producto si existe
    # producto_id = models.IntegerField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Item de Pedido'
        verbose_name_plural = 'Items de Pedido'
    
    def __str__(self):
        return f"{self.cantidad}x {self.nombre_producto} - Pedido #{self.pedido.id}"
    
    def subtotal(self):
        """Calcula el subtotal del item"""
        return self.cantidad * self.precio_unitario
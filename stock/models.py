# stock/models.py
from django.db import models
from django.conf import settings
from inventario.models import Producto
from proveedores.models import Proveedor

Usuario = settings.AUTH_USER_MODEL


class MovimientoStock(models.Model):
    TIPOS = [('ENTRADA', 'Entrada'), ('SALIDA', 'Salida')]

    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='stock_producto_set')
    tipo = models.CharField(max_length=10, choices=TIPOS)
    cantidad = models.PositiveIntegerField()
    fecha = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='stock_usuario_set')
    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='movimientos_stock_proveedor'
    )

    class Meta:
        db_table = 'inventario_movimientostock'
        managed = False

    def __str__(self):
        return f"{self.tipo} - {self.producto.nombre} ({self.cantidad} unidades)"


class Reabastecimiento(models.Model):
    """Registro de reabastecimientos realizados"""
    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.PROTECT,
        related_name='reabastecimientos'
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name='reabastecimientos'
    )
    cantidad = models.PositiveIntegerField()
    costo_unitario = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    costo_total = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    notas = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    realizado_por = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        related_name='reabastecimientos_realizados'
    )

    class Meta:
        ordering = ['-fecha']

    def __str__(self):
        return f"Reabastecimiento {self.producto.nombre} - {self.cantidad} unidades"

    def save(self, *args, **kwargs):
        # Calcular costo total si hay costo unitario
        if self.costo_unitario and self.cantidad:
            self.costo_total = self.costo_unitario * self.cantidad
        super().save(*args, **kwargs)


from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from django.utils import timezone
from django.apps import apps


class Proveedor(models.Model):
    """Modelo para gestionar proveedores"""
    nombre = models.CharField(max_length=200, unique=True)
    rut = models.CharField(max_length=12, unique=True, blank=True, null=True)
    contacto = models.CharField(max_length=200, help_text="Nombre de persona de contacto")
    email = models.EmailField()
    telefono = models.CharField(max_length=20)
    direccion = models.TextField(blank=True)
    activo = models.BooleanField(default=True)
    notas = models.TextField(blank=True, help_text="Notas adicionales sobre el proveedor")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Proveedor"
        verbose_name_plural = "Proveedores"
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

    def total_ordenes(self):
        """Retorna el total de órdenes de compra realizadas"""
        return self.ordenes.count()

    def total_gastado(self):
        """Retorna el total gastado con este proveedor"""
        return self.ordenes.filter(estado='completada').aggregate(
            total=models.Sum('total')
        )['total'] or Decimal('0.00')


class OrdenCompra(models.Model):
    """Modelo para órdenes de compra a proveedores"""
    ESTADO_CHOICES = [
        ('borrador', 'Borrador'),
        ('enviada', 'Enviada'),
        ('confirmada', 'Confirmada'),
        ('recibida', 'Recibida'),
        ('completada', 'Completada'),
        ('cancelada', 'Cancelada'),
    ]

    proveedor = models.ForeignKey(Proveedor, on_delete=models.PROTECT, related_name='ordenes')
    numero_orden = models.CharField(max_length=50, unique=True, editable=False)
    fecha_orden = models.DateTimeField(default=timezone.now)
    fecha_esperada = models.DateField(null=True, blank=True, help_text="Fecha esperada de entrega")
    fecha_recepcion = models.DateTimeField(null=True, blank=True)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='borrador')
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    impuestos = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notas = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Orden de Compra"
        verbose_name_plural = "Órdenes de Compra"
        ordering = ['-fecha_orden']

    def __str__(self):
        return f"OC-{self.numero_orden} - {self.proveedor.nombre}"

    def save(self, *args, **kwargs):
        if not self.numero_orden:
            # Generar número de orden automático
            ultimo = OrdenCompra.objects.order_by('-id').first()
            if ultimo:
                numero = int(ultimo.numero_orden) + 1
            else:
                numero = 1
            self.numero_orden = str(numero).zfill(6)
        super().save(*args, **kwargs)

    def calcular_totales(self):
        """Calcula y actualiza los totales de la orden"""
        detalles = self.detalles.all()
        self.subtotal = sum(d.subtotal() for d in detalles)
        self.impuestos = self.subtotal * Decimal('0.19')  # IVA 19%
        self.total = self.subtotal + self.impuestos
        self.save()

    def cantidad_items(self):
        """Retorna la cantidad total de items en la orden"""
        return self.detalles.count()

    def cantidad_productos(self):
        """Retorna la cantidad total de productos ordenados"""
        return self.detalles.aggregate(
            total=models.Sum('cantidad')
        )['total'] or 0


class DetalleOrdenCompra(models.Model):
    """Detalle de productos en una orden de compra"""
    orden = models.ForeignKey(OrdenCompra, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey('inventario.Producto', on_delete=models.PROTECT)
    cantidad = models.IntegerField(validators=[MinValueValidator(1)])
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    cantidad_recibida = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    notas = models.TextField(blank=True)

    class Meta:
        verbose_name = "Detalle de Orden"
        verbose_name_plural = "Detalles de Orden"
        unique_together = ['orden', 'producto']

    def __str__(self):
        return f"{self.producto.nombre} - {self.cantidad} unidades"

    def subtotal(self):
        """Calcula el subtotal del detalle"""
        return self.cantidad * self.precio_unitario

    def pendiente_recibir(self):
        """Cantidad pendiente de recibir"""
        return self.cantidad - self.cantidad_recibida

    def esta_completo(self):
        """Verifica si el detalle está completamente recibido"""
        return self.cantidad_recibida >= self.cantidad


class RecepcionMercancia(models.Model):
    orden = models.ForeignKey(OrdenCompra, on_delete=models.PROTECT, related_name='recepciones')
    fecha_recepcion = models.DateTimeField(default=timezone.now)
    recibido_por = models.CharField(max_length=200)
    notas = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Recepción OC-{self.orden.numero_orden}"


class DetalleRecepcion(models.Model):
    recepcion = models.ForeignKey(
        RecepcionMercancia,
        on_delete=models.CASCADE,
        related_name='detalles'
    )
    detalle_orden = models.ForeignKey(
        DetalleOrdenCompra,
        on_delete=models.CASCADE
    )
    cantidad_recibida = models.PositiveIntegerField()
    en_buen_estado = models.BooleanField(default=True)
    observaciones = models.CharField(max_length=255, blank=True)

    def save(self, *args, **kwargs):
        creado = self.pk is None
        super().save(*args, **kwargs)

        if creado and self.en_buen_estado:
            MovimientoStock = apps.get_model('inventario', 'MovimientoStock')

            producto = self.detalle_orden.producto


            #producto.stock_actual += self.cantidad_recibida
            #producto.save(update_fields=['stock_actual'])

            
            MovimientoStock.objects.create(
                producto=producto,
                tipo='ENTRADA',
                cantidad=self.cantidad_recibida,
                usuario=None,
                proveedor=None
            )
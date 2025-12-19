#inventario/models.py
from django.db import models
from django.utils import timezone
from datetime import timedelta
import uuid
from django.conf import settings

Usuario = settings.AUTH_USER_MODEL  # 'usuarios.Usuario'


def default_fecha_vencimiento():
    return timezone.now().date() + timedelta(days=7)


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Subcategoria(models.Model):
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name='subcategorias')
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.categoria.nombre} - {self.nombre}"


# ==========================
# 🆕 PROVEEDOR
# ==========================
class Proveedor(models.Model):
    nombre = models.CharField(max_length=150)
    rut = models.CharField(max_length=20, blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    direccion = models.CharField(max_length=255, blank=True)
    activo = models.BooleanField(default=True)

    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    codigo = models.CharField(max_length=10, unique=True, blank=True)
    descripcion = models.TextField(blank=True)

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        related_name='inventario_categoria_set'
    )

    subcategoria = models.ForeignKey(
        Subcategoria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='inventario_subcategoria_set'
    )

    proveedor = models.ForeignKey(
        'proveedores.Proveedor',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    stock_actual = models.PositiveIntegerField(default=0)
    stock_minimo = models.PositiveIntegerField(default=10)

    precio_compra = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)

    activo = models.BooleanField(default=True)
    destacado = models.BooleanField(default=False)

    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)

    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        if not self.codigo:
            self.codigo = str(uuid.uuid4().hex[:6].upper())
        super().save(*args, **kwargs)



class Venta(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='ventas_inventario')
    cantidad = models.PositiveIntegerField()
    total = models.DecimalField(max_digits=10, decimal_places=2)
    fecha = models.DateTimeField(auto_now_add=True)
    vendido_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, related_name='inventario_vendido_por_set')


class Reserva(models.Model):
    PENDIENTE = 'PENDIENTE'
    CONFIRMADA = 'CONFIRMADA'
    CANCELADA = 'CANCELADA'

    ESTADOS = [
        (PENDIENTE, 'Pendiente'),
        (CONFIRMADA, 'Confirmada'),
        (CANCELADA, 'Cancelada'),
    ]

    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='reservas_inventario')

    # Datos del cliente (para historial)
    cliente_nombre = models.CharField(max_length=150)
    cliente_email = models.EmailField(blank=True)

    cantidad = models.PositiveIntegerField()
    fecha_reserva = models.DateField(default=timezone.now)
    fecha_vencimiento = models.DateField(default=default_fecha_vencimiento)
    estado = models.CharField(max_length=20, choices=ESTADOS, default=PENDIENTE)
    creado_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='inventario_creado_por_set')

    def __str__(self):
        return f"Reserva de {self.producto.nombre} para {self.cliente_nombre}"


class MovimientoStock(models.Model):
    TIPOS = [('ENTRADA', 'Entrada'), ('SALIDA', 'Salida')]

    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='movimientos_stock')
    tipo = models.CharField(max_length=10, choices=TIPOS)
    cantidad = models.PositiveIntegerField()
    fecha = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, related_name='inventario_usuario_set')

    # 🆕 Proveedor opcional para la ENTRADA
    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='movimientos_inventario'
    )


class Alerta(models.Model):
    mensaje = models.CharField(max_length=200)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='alertas', null=True, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    resuelta = models.BooleanField(default=False)

    def __str__(self):
        return f"⚠️ {self.mensaje} ({'Resuelta' if self.resuelta else 'Activa'})"


class Banner(models.Model):
    titulo = models.CharField(max_length=100, blank=True)
    imagen = models.ImageField(upload_to='banners/')
    activo = models.BooleanField(default=True)
    orden = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.titulo or f"Banner {self.id}"

from django.db import models
from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.utils import timezone
from .managers import LogAccionManager, PerfilComportamientoManager, EventoCarritoManager


class LogAccion(models.Model):
    TIPO_ACCION = [
        ('CREATE', 'Creación'), ('UPDATE', 'Modificación'), ('DELETE', 'Eliminación'),
        ('VIEW', 'Visualización'), ('LOGIN', 'Inicio de sesión'), ('LOGOUT', 'Cierre de sesión'),
        ('PURCHASE', 'Compra'), ('RESERVE', 'Reserva'), ('PAYMENT', 'Pago'),
        ('STOCK_IN', 'Entrada de stock'), ('STOCK_OUT', 'Salida de stock'),
    ]
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='acciones_realizadas')
    accion = models.CharField(max_length=20, choices=TIPO_ACCION)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True, related_name='auditoria_content_type_set')
    object_id = models.PositiveIntegerField(null=True, blank=True)
    objeto_afectado = GenericForeignKey('content_type', 'object_id')
    descripcion = models.TextField(blank=True)
    datos_antes = models.JSONField(null=True, blank=True)
    datos_despues = models.JSONField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    modulo = models.CharField(max_length=50, blank=True)
    criticidad = models.CharField(max_length=10, choices=[('LOW', 'Baja'), ('MEDIUM', 'Media'), ('HIGH', 'Alta')], default='LOW')
    objects = LogAccionManager()
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Log de Acción'
        verbose_name_plural = 'Logs de Acciones'
        indexes = [models.Index(fields=['-timestamp', 'usuario']), models.Index(fields=['accion', 'modulo'])]
    
    def __str__(self):
        usuario_str = self.usuario.username if self.usuario else 'Anónimo'
        return f"{usuario_str} - {self.get_accion_display()} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
    
    def get_cambios_legibles(self):
        if not self.datos_antes or not self.datos_despues:
            return {}
        cambios = {}
        for campo in self.datos_antes.keys():
            antes = self.datos_antes.get(campo)
            despues = self.datos_despues.get(campo)
            if antes != despues:
                cambios[campo] = {'antes': antes, 'despues': despues}
        return cambios


class LogSesion(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sesiones')
    session_key = models.CharField(max_length=40, blank=True)
    login_timestamp = models.DateTimeField(auto_now_add=True)
    logout_timestamp = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    dispositivo = models.CharField(max_length=50, blank=True)
    navegador = models.CharField(max_length=50, blank=True)
    duracion_segundos = models.IntegerField(null=True, blank=True)
    paginas_visitadas = models.JSONField(default=list, blank=True)
    
    class Meta:
        ordering = ['-login_timestamp']
        verbose_name = 'Log de Sesión'
        verbose_name_plural = 'Logs de Sesiones'
    
    def __str__(self):
        return f"{self.usuario.username} - {self.login_timestamp.strftime('%Y-%m-%d %H:%M')}"
    
    def calcular_duracion(self):
        if self.logout_timestamp:
            delta = self.logout_timestamp - self.login_timestamp
            self.duracion_segundos = int(delta.total_seconds())
            self.save()
            return self.duracion_segundos
        return None


class PerfilComportamientoCliente(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='perfil_comportamiento')
    total_compras = models.IntegerField(default=0)
    monto_total_gastado = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    ticket_promedio = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    productos_mas_comprados = models.JSONField(default=list, blank=True)
    categorias_preferidas = models.JSONField(default=list, blank=True)
    ultima_compra = models.DateTimeField(null=True, blank=True)
    dias_promedio_entre_compras = models.IntegerField(null=True, blank=True)
    hora_preferida_compra = models.IntegerField(null=True, blank=True)
    segmento_cliente = models.CharField(max_length=20, choices=[
        ('NUEVO', 'Nuevo'), ('OCASIONAL', 'Ocasional'), ('RECURRENTE', 'Recurrente'),
        ('VIP', 'VIP'), ('INACTIVO', 'Inactivo'),
    ], default='NUEVO')
    propenso_descuento = models.BooleanField(default=False)
    interesado_novedades = models.BooleanField(default=False)
    valor_vida_cliente = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    actualizado_en = models.DateTimeField(auto_now=True)
    objects = PerfilComportamientoManager()
    
    class Meta:
        verbose_name = 'Perfil de Comportamiento'
        verbose_name_plural = 'Perfiles de Comportamiento'
    
    def __str__(self):
        return f"{self.usuario.username} - {self.segmento_cliente}"
    
    def actualizar_perfil(self):
        from django.db.models import Sum, Avg
        from django.apps import apps
        try:
            Venta = apps.get_model('ventas', 'Venta')
            ventas = Venta.objects.filter(usuario=self.usuario, estado='PAGADO')
            self.total_compras = ventas.count()
            stats = ventas.aggregate(total=Sum('total'), promedio=Avg('total'))
            self.monto_total_gastado = stats['total'] or 0
            self.ticket_promedio = stats['promedio'] or 0
            ultima = ventas.order_by('-fecha_creacion').first()
            if ultima:
                self.ultima_compra = ultima.fecha_creacion
            if self.total_compras == 0:
                self.segmento_cliente = 'NUEVO'
            elif self.total_compras <= 2:
                self.segmento_cliente = 'OCASIONAL'
            elif self.monto_total_gastado >= 500000:
                self.segmento_cliente = 'VIP'
            elif self.total_compras >= 5:
                self.segmento_cliente = 'RECURRENTE'
            if self.ultima_compra:
                dias_inactivo = (timezone.now() - self.ultima_compra).days
                if dias_inactivo > 180:
                    self.segmento_cliente = 'INACTIVO'
            self.save()
        except:
            pass


class EventoCarrito(models.Model):
    TIPO_EVENTO = [
        ('ADD', 'Producto agregado'), ('REMOVE', 'Producto eliminado'),
        ('UPDATE', 'Cantidad modificada'), ('CHECKOUT_INTENT', 'Intento de checkout'),
        ('ABANDONED', 'Carrito abandonado'), ('CONVERTED', 'Convertido en venta'),
    ]
    session_key = models.CharField(max_length=40)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='auditoria_usuario_set')
    tipo_evento = models.CharField(max_length=20, choices=TIPO_EVENTO)
    producto_id = models.IntegerField(null=True, blank=True)
    cantidad = models.IntegerField(null=True, blank=True)
    valor_carrito = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    objects = EventoCarritoManager()
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Evento de Carrito'
        verbose_name_plural = 'Eventos de Carrito'
    
    def __str__(self):
        return f"{self.get_tipo_evento_display()} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"

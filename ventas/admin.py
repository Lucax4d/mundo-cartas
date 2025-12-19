from django.contrib import admin
from .models import Venta, DetalleVenta


class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 0
    # readonly_fields = ['id', 'total']  # Campos válidos únicamente
    # Campo 'total' no existe en DetalleVenta
    can_delete = False


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ['id', 'total']  # Campos válidos únicamente
    # # list_filter = []  # Deshabilitado temporalmente
    # search_fields = ['usuario__username', 'usuario__email', 'id']
    search_fields = ['id']  # Campos inválidos eliminados: usuario__username, usuario__email
    readonly_fields = ['id', 'total']  # Campos válidos únicamente
    ordering = ['-id']  # fecha_creacion no existe
    inlines = [DetalleVentaInline]
    
    fieldsets = (
        ('Cliente', {
            'fields': ('usuario',)
        }),
        ('Información de Venta', {
            'fields': ('fecha_creacion', 'estado', 'metodo_pago')
        }),
        ('Montos', {
            'fields': ('subtotal', 'descuento', 'total')
        }),
        ('Webpay', {
            'fields': ('token_webpay', 'orden_compra'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        return False  # No permitir crear ventas desde el admin
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(DetalleVenta)
class DetalleVentaAdmin(admin.ModelAdmin):
    list_display = ['id']
    search_fields = ['id']

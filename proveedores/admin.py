from django.contrib import admin
from .models import Proveedor, OrdenCompra, DetalleOrdenCompra, RecepcionMercancia, DetalleRecepcion

@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'rut', 'contacto', 'email', 'telefono', 'activo']
    list_filter = ['activo', 'created_at']
    search_fields = ['nombre', 'rut', 'email', 'contacto']
    ordering = ['nombre']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'rut', 'activo')
        }),
        ('Contacto', {
            'fields': ('contacto', 'email', 'telefono', 'direccion')
        }),
        ('Notas', {
            'fields': ('notas',),
            'classes': ('collapse',)
        }),
        ('Información del Sistema', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class DetalleOrdenInline(admin.TabularInline):
    model = DetalleOrdenCompra
    extra = 1
    fields = ['producto', 'cantidad', 'precio_unitario', 'cantidad_recibida']
    readonly_fields = ['cantidad_recibida']


@admin.register(OrdenCompra)
class OrdenCompraAdmin(admin.ModelAdmin):
    list_display = ['numero_orden', 'proveedor', 'fecha_orden', 'estado', 'total', 'cantidad_items']
    list_filter = ['estado', 'fecha_orden', 'proveedor']
    search_fields = ['numero_orden', 'proveedor__nombre']
    readonly_fields = ['numero_orden', 'subtotal', 'impuestos', 'total', 'created_at', 'updated_at']
    inlines = [DetalleOrdenInline]
    
    fieldsets = (
        ('Información de la Orden', {
            'fields': ('numero_orden', 'proveedor', 'estado')
        }),
        ('Fechas', {
            'fields': ('fecha_orden', 'fecha_esperada', 'fecha_recepcion')
        }),
        ('Totales', {
            'fields': ('subtotal', 'impuestos', 'total')
        }),
        ('Notas', {
            'fields': ('notas',)
        }),
        ('Información del Sistema', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def cantidad_items(self, obj):
        return obj.cantidad_items()
    cantidad_items.short_description = 'Items'


@admin.register(DetalleOrdenCompra)
class DetalleOrdenCompraAdmin(admin.ModelAdmin):
    list_display = ['orden', 'producto', 'cantidad', 'precio_unitario', 'cantidad_recibida', 'pendiente_recibir']
    list_filter = ['orden__estado', 'orden__proveedor']
    search_fields = ['producto__nombre', 'orden__numero_orden']
    
    def pendiente_recibir(self, obj):
        return obj.pendiente_recibir()
    pendiente_recibir.short_description = 'Pendiente'


class DetalleRecepcionInline(admin.TabularInline):
    model = DetalleRecepcion
    extra = 1
    fields = ['detalle_orden', 'cantidad_recibida', 'en_buen_estado', 'observaciones']


@admin.register(RecepcionMercancia)
class RecepcionMercanciaAdmin(admin.ModelAdmin):
    list_display = ['orden', 'fecha_recepcion', 'recibido_por']
    list_filter = ['fecha_recepcion']
    search_fields = ['orden__numero_orden', 'recibido_por']
    readonly_fields = ['created_at']
    inlines = [DetalleRecepcionInline]
    
    fieldsets = (
        ('Información de Recepción', {
            'fields': ('orden', 'fecha_recepcion', 'recibido_por')
        }),
        ('Observaciones', {
            'fields': ('notas',)
        }),
        ('Información del Sistema', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
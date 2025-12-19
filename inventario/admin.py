from django.contrib import admin
from .models import Alerta, Banner, Categoria, MovimientoStock, Producto, Proveedor, Reserva, Subcategoria

class BannerAdmin(admin.ModelAdmin):
    list_display = ('id', 'titulo', 'activo', 'orden')
    list_editable = ('activo', 'orden')

admin.site.register(Banner, BannerAdmin)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['id']
    search_fields = ['id']

@admin.register(Subcategoria)
class SubcategoriaAdmin(admin.ModelAdmin):
    list_display = ['id']
    search_fields = ['id']

@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ['id']
    search_fields = ['id']

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['id']
    search_fields = ['id']

@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ['id', 'producto', 'estado']
    search_fields = ['id']
    list_filter = ['estado']

@admin.register(MovimientoStock)
class MovimientoStockAdmin(admin.ModelAdmin):
    list_display = ['id', 'producto', 'cantidad']
    search_fields = ['id']
@admin.register(Alerta)
class AlertaAdmin(admin.ModelAdmin):
    list_display = ['id']
    search_fields = ['id']

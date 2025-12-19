from django.contrib import admin
from .models import MovimientoStock, Reabastecimiento
# Registra aquí los modelos de stock
# Ejemplo:
# @admin.register(MiModelo)
# class MiModeloAdmin(admin.ModelAdmin):
#     list_display = ['id', 'nombre']


@admin.register(MovimientoStock)
class MovimientoStockAdmin(admin.ModelAdmin):
    list_display = ['id']
    search_fields = ['id']

@admin.register(Reabastecimiento)
class ReabastecimientoAdmin(admin.ModelAdmin):
    list_display = ['producto', 'proveedor', 'cantidad', 'costo_total', 'fecha', 'realizado_por']
    list_filter = ['fecha', 'proveedor']
    search_fields = ['producto__nombre', 'proveedor__nombre']
    date_hierarchy = 'fecha'
    readonly_fields = ['fecha']
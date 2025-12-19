from django.contrib import admin
from .models import Reserva


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ['id', 'producto', 'estado']  # Campos válidos únicamente
    # list_filter = ['estado']  # Solo campos existentes
    list_filter = ['estado']  # Solo campos existentes  # Campos inválidos eliminados: fecha_creacion, fecha_expiracion
    # search_fields = ['usuario__username', 'producto__nombre']
    # # readonly_fields = []  # Deshabilitado temporalmente
    ordering = ['-id']  # fecha_creacion no existe
    
    fieldsets = (
        ('Información de Reserva', {
            'fields': ('usuario', 'producto', 'cantidad')
        }),
        ('Estado', {
            'fields': ('estado', 'fecha_creacion', 'fecha_expiracion')
        }),
        ('Notas', {
            'fields': ('notas',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['marcar_como_completada', 'marcar_como_cancelada']
    
    def marcar_como_completada(self, request, queryset):
        count = queryset.update(estado='COMPLETADA')
        self.message_user(request, f"{count} reserva(s) marcada(s) como completada(s).")
    marcar_como_completada.short_description = "Marcar como completada"
    
    def marcar_como_cancelada(self, request, queryset):
        count = queryset.update(estado='CANCELADA')
        self.message_user(request, f"{count} reserva(s) marcada(s) como cancelada(s).")
    marcar_como_cancelada.short_description = "Marcar como cancelada"

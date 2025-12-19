from django.contrib import admin
from .models import LogAccion, LogSesion, PerfilComportamientoCliente, EventoCarrito


@admin.register(LogAccion)
class LogAccionAdmin(admin.ModelAdmin):
    # list_display = ['timestamp', 'usuario', 'accion', 'modulo', 'descripcion_corta', 'criticidad']
    list_display = ['timestamp', 'usuario', 'accion', 'modulo', 'criticidad']  # Campos inválidos eliminados: descripcion_corta
    list_filter = ['accion', 'modulo', 'criticidad', 'timestamp']
    # search_fields = ['usuario__username', 'descripcion']
    search_fields = ['descripcion']  # Campos inválidos eliminados: usuario__username
    readonly_fields = ('usuario', 'accion', 'content_type', 'object_id', 'descripcion', 
                      'datos_antes', 'datos_despues', 'ip_address', 'user_agent', 
                      'timestamp', 'modulo', 'criticidad')
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    
    def has_add_permission(self, request):
        return False
    
    def descripcion_corta(self, obj):
        return obj.descripcion[:80] + '...' if len(obj.descripcion) > 80 else obj.descripcion
    descripcion_corta.short_description = 'Descripción'


@admin.register(LogSesion)
class LogSesionAdmin(admin.ModelAdmin):
    # list_display = ['usuario', 'login_timestamp', 'logout_timestamp', 'duracion_formateada', 'ip_address']
    list_display = ['usuario', 'login_timestamp', 'logout_timestamp', 'ip_address']  # Campos inválidos eliminados: duracion_formateada
    list_filter = ['login_timestamp']
    # search_fields = ['usuario__username', 'ip_address']
    search_fields = ['ip_address']  # Campos inválidos eliminados: usuario__username
    readonly_fields = ('usuario', 'session_key', 'login_timestamp', 'logout_timestamp',
                      'ip_address', 'user_agent', 'dispositivo', 'navegador',
                      'duracion_segundos', 'paginas_visitadas')
    date_hierarchy = 'login_timestamp'
    ordering = ['-login_timestamp']
    
    def has_add_permission(self, request):
        return False
    
    def duracion_formateada(self, obj):
        if obj.duracion_segundos:
            minutos = obj.duracion_segundos // 60
            segundos = obj.duracion_segundos % 60
            return f"{minutos}m {segundos}s"
        return "Activa"
    duracion_formateada.short_description = 'Duración'


@admin.register(PerfilComportamientoCliente)
class PerfilComportamientoClienteAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'segmento_cliente', 'total_compras', 'monto_total_gastado', 'ticket_promedio', 'ultima_compra']
    list_filter = ['segmento_cliente', 'propenso_descuento']
    # search_fields = ['usuario__username']
    readonly_fields = ('usuario', 'total_compras', 'monto_total_gastado', 'ticket_promedio',
                      'productos_mas_comprados', 'categorias_preferidas', 'ultima_compra',
                      'dias_promedio_entre_compras', 'hora_preferida_compra',
                      'valor_vida_cliente', 'actualizado_en')
    ordering = ['-monto_total_gastado']
    actions = ['actualizar_perfiles']
    
    def actualizar_perfiles(self, request, queryset):
        for perfil in queryset:
            perfil.actualizar_perfil()
        self.message_user(request, f"{queryset.count()} perfiles actualizados.")
    actualizar_perfiles.short_description = "Actualizar perfiles seleccionados"


@admin.register(EventoCarrito)
class EventoCarritoAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'usuario', 'tipo_evento', 'producto_id', 'cantidad']
    list_filter = ['tipo_evento', 'timestamp']
    # search_fields = ['session_key', 'usuario__username']
    search_fields = ['session_key']  # Campos inválidos eliminados: usuario__username
    readonly_fields = ('session_key', 'usuario', 'tipo_evento', 'producto_id',
                      'cantidad', 'valor_carrito', 'timestamp')
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    
    def has_add_permission(self, request):
        return False

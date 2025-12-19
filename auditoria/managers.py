from django.db import models
from django.db.models import Count, Sum, Avg
from django.utils import timezone
from datetime import timedelta


class LogAccionManager(models.Manager):
    def acciones_criticas(self):
        return self.filter(criticidad='HIGH')
    
    def por_usuario(self, usuario):
        return self.filter(usuario=usuario)
    
    def cambios_productos(self):
        return self.filter(modulo='inventario', accion__in=['CREATE', 'UPDATE', 'DELETE'])
    
    def movimientos_stock(self):
        return self.filter(accion__in=['STOCK_IN', 'STOCK_OUT'])
    
    def ultimas_24h(self):
        return self.filter(timestamp__gte=timezone.now() - timedelta(hours=24))
    
    def resumen_actividad_usuario(self, usuario, dias=30):
        fecha_inicio = timezone.now() - timedelta(days=dias)
        acciones = self.filter(usuario=usuario, timestamp__gte=fecha_inicio)
        return {
            'total_acciones': acciones.count(),
            'por_tipo': acciones.values('accion').annotate(cantidad=Count('id')),
            'acciones_criticas': acciones.filter(criticidad='HIGH').count(),
        }


class PerfilComportamientoManager(models.Manager):
    def clientes_vip(self):
        return self.filter(segmento_cliente='VIP')
    
    def clientes_inactivos(self):
        return self.filter(segmento_cliente='INACTIVO')
    
    def reactivacion_potencial(self):
        fecha_limite = timezone.now() - timedelta(days=90)
        return self.filter(total_compras__gte=3, ultima_compra__lt=fecha_limite).exclude(segmento_cliente='VIP')
    
    def oportunidades_upselling(self):
        return self.filter(total_compras__gte=3, ticket_promedio__lt=50000, segmento_cliente__in=['OCASIONAL', 'RECURRENTE'])


class EventoCarritoManager(models.Manager):
    def carritos_abandonados(self, horas=24):
        fecha_limite = timezone.now() - timedelta(hours=horas)
        sesiones_con_productos = self.filter(tipo_evento='ADD', timestamp__gte=fecha_limite).values_list('session_key', flat=True).distinct()
        sesiones_convertidas = self.filter(tipo_evento='CONVERTED', timestamp__gte=fecha_limite).values_list('session_key', flat=True).distinct()
        return self.filter(session_key__in=sesiones_con_productos).exclude(session_key__in=sesiones_convertidas)
    
    def tasa_conversion(self, dias=30):
        fecha_inicio = timezone.now() - timedelta(days=dias)
        total_carritos = self.filter(tipo_evento='ADD', timestamp__gte=fecha_inicio).values('session_key').distinct().count()
        carritos_convertidos = self.filter(tipo_evento='CONVERTED', timestamp__gte=fecha_inicio).values('session_key').distinct().count()
        return (carritos_convertidos / total_carritos * 100) if total_carritos else 0
    
    def productos_mas_abandonados(self, limite=10):
        return self.filter(tipo_evento='ADD').values('producto_id').annotate(veces_agregado=Count('id')).order_by('-veces_agregado')[:limite]

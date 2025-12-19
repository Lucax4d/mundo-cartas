# proveedores/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.apps import apps


#@receiver(post_save, sender='proveedores.DetalleRecepcion')
#def crear_movimiento_entrada(sender, instance, created, **kwargs):
    #if not created or not instance.en_buen_estado:
        #return

    #MovimientoStock = apps.get_model('stock', 'MovimientoStock')

    #producto = instance.detalle_orden.producto

    #MovimientoStock.objects.create(
        #producto=producto,
        #tipo='ENTRADA',
        #cantidad=instance.cantidad_recibida,
        #usuario=None
    #)

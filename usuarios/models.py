from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Usuario(AbstractUser):
    class Roles(models.TextChoices):
        ADMIN = 'ADMIN', _('Administrador')
        VENDEDOR = 'VENDEDOR', _('Vendedor')
        COMPRADOR = 'COMPRADOR', _('Comprador')  

    rol = models.CharField(
        max_length=20,
        choices=Roles.choices,
        default=Roles.COMPRADOR
    )

    @property
    def es_admin(self):
        return self.rol == self.Roles.ADMIN

    @property
    def es_vendedor(self):
        return self.rol == self.Roles.VENDEDOR

    @property
    def es_comprador(self):
        return self.rol == self.Roles.COMPRADOR

    @property
    def tiene_reservas(self):
        from inventario.models import Reserva
        return Reserva.objects.filter(creado_por=self).exists()

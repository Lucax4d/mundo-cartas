from django.test import TestCase
from .models import Usuario

class UsuarioTest(TestCase):
    def test_crear_usuario_admin(self):
        u = Usuario.objects.create_user(username='admin', password='1234', rol=Usuario.ADMIN)
        self.assertTrue(u.es_admin())

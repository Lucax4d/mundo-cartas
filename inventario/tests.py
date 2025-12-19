from django.test import TestCase
from django.utils import timezone
from usuarios.models import Usuario
from .models import Categoria, Producto, Venta

class ModeloProductoTest(TestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nombre='Cartas TCG')

    def test_crear_producto(self):
        p = Producto.objects.create(
            nombre='Booster Pack',
            codigo='BP001',
            categoria=self.categoria,
            stock_actual=10,
            stock_minimo=2,
            precio=1990
        )
        self.assertEqual(p.nombre, 'Booster Pack')
        self.assertFalse(p.sin_stock)

class VentaTest(TestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nombre='Accesorios')
        self.producto = Producto.objects.create(
            nombre='Protector',
            codigo='PROT01',
            categoria=self.categoria,
            stock_actual=5,
            stock_minimo=1,
            precio=1000
        )
        self.usuario = Usuario.objects.create_user(username='vendedor', password='1234')

    def test_registro_venta(self):
        venta = Venta.objects.create(
            producto=self.producto,
            cantidad=2,
            total=2000,
            vendido_por=self.usuario,
        )
        self.assertEqual(venta.total, 2000)
        self.assertEqual(venta.producto, self.producto)

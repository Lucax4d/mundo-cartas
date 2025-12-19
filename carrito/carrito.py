# carrito/carrito.py
from django.shortcuts import get_object_or_404
from inventario.models import Producto  # ← Cambiar esta línea

class Carrito:

    def __init__(self, request):
        self.session = request.session
        carrito = self.session.get("carrito")

        if not carrito:
            self.session["carrito"] = {}
            carrito = self.session["carrito"]

        self.carrito = carrito

    def agregar(self, producto_id):
        producto = get_object_or_404(Producto, id=producto_id)
        id = str(producto.id)

        if id not in self.carrito:
            self.carrito[id] = {
                "nombre": producto.nombre,
                "precio": float(producto.precio),
                "cantidad": 1,
                "subtotal": float(producto.precio),
            }
        else:
            self.carrito[id]["cantidad"] += 1
            self.carrito[id]["subtotal"] = (
                self.carrito[id]["cantidad"] * self.carrito[id]["precio"]
            )

        self.session.modified = True

    def eliminar(self, producto_id):
        id = str(producto_id)
        if id in self.carrito:
            del self.carrito[id]
            self.session.modified = True

    def limpiar(self):
        self.session["carrito"] = {}
        self.session.modified = True
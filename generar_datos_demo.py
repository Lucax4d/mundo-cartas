import os
import random
from datetime import timedelta
from django.utils import timezone
from usuarios.models import Usuario
from inventario.models import Categoria, Subcategoria, Producto, MovimientoStock, Reserva, Venta, Alerta

# ===============================
# 👤 USUARIOS DEMO
# ===============================
usuarios_demo = [
    {"username": "admin_demo", "password": "admin123", "rol": "ADMIN", "email": "admin@mundo_cartas.cl"},
    {"username": "vendedor_demo", "password": "vendedor123", "rol": "VENDEDOR", "email": "vendedor@mundo_cartas.cl"},
]

for u in usuarios_demo:
    user, creado = Usuario.objects.get_or_create(
        username=u["username"],
        defaults={"email": u["email"], "rol": u["rol"]},
    )
    if creado:
        user.set_password(u["password"])
        user.save()
        print(f"✅ Usuario creado: {u['username']}")
    else:
        print(f"⚙️ Usuario existente: {u['username']}")

admin = Usuario.objects.get(username="admin_demo")
vendedor = Usuario.objects.get(username="vendedor_demo")

# ===============================
# 🗂️ CATEGORÍAS Y SUBCATEGORÍAS
# ===============================
categorias_data = {
    "TCG": ["Pokémon", "Yu-Gi-Oh!", "Magic: The Gathering"],
    "Accesorios": ["Fundas", "Mats", "Deck Boxes"],
    "Board Games": ["Clásicos", "Estrategia", "Familiares"]
}

categorias = {}
subcategorias = {}
for cat, subs in categorias_data.items():
    c, _ = Categoria.objects.get_or_create(nombre=cat)
    categorias[cat] = c
    for sub in subs:
        s, _ = Subcategoria.objects.get_or_create(nombre=sub, categoria=c)
        subcategorias[sub] = s

print("📚 Categorías y subcategorías listas.")

# ===============================
# 🧾 PRODUCTOS (con fallback de imagen)
# ===============================
imagenes_demo = [
    "https://images.pokemontcg.io/swsh9/18_hires.png",
    "https://images.pokemontcg.io/sv2/42_hires.png",
    "https://images.pokemontcg.io/base1/4_hires.png",
    "https://images.pokemontcg.io/sm75/9_hires.png",
    "https://images.pokemontcg.io/swsh4/25_hires.png"
]
placeholder = "https://via.placeholder.com/300x300.png?text=Mundo+Cartas"

productos_data = [
    ("Charizard VSTAR", "Pokémon", 19990, 20),
    ("Mew EX", "Pokémon", 14990, 15),
    ("Pikachu VMAX", "Pokémon", 17990, 10),
    ("Booster Scarlet Violet", "Pokémon", 5990, 80),
    ("Blue-Eyes White Dragon", "Yu-Gi-Oh!", 9990, 8),
    ("Dark Magician", "Yu-Gi-Oh!", 8990, 5),
    ("Red-Eyes Black Dragon", "Yu-Gi-Oh!", 7490, 12),
    ("Booster Legacy Pack", "Yu-Gi-Oh!", 3990, 60),
    ("Black Lotus", "Magic: The Gathering", 99990, 1),
    ("Island Foil", "Magic: The Gathering", 1990, 40),
    ("Deck Box Ultra Pro", "Deck Boxes", 7990, 20),
    ("Mat Eevee Edition", "Mats", 12990, 15),
    ("Fundas Dragon Shield", "Fundas", 9990, 25),
    ("Catan Edición Plus", "Estrategia", 34990, 10),
    ("Carcassonne", "Clásicos", 25990, 7),
    ("Dixit Original", "Familiares", 29990, 6)
]

productos = []
for nombre, subcat, precio, stock in productos_data:
    sub = subcategorias.get(subcat)
    categoria = sub.categoria
    producto, _ = Producto.objects.get_or_create(
        nombre=nombre,
        defaults={
            "codigo": f"{nombre[:3].upper()}{random.randint(100,999)}",
            "descripcion": f"Producto de la categoría {categoria} - subcategoría {subcat}.",
            "categoria": categoria,
            "subcategoria": sub,
            "precio": precio,
            "stock_actual": stock,
            "stock_minimo": 3,
            "destacado": random.choice([True, False]),
            "imagen": random.choice(imagenes_demo + [placeholder])
        }
    )
    productos.append(producto)

print(f"🧩 {len(productos)} productos creados o actualizados.")

# ===============================
# 📦 MOVIMIENTOS Y VENTAS
# ===============================
for _ in range(50):
    producto = random.choice(productos)
    tipo = random.choice([MovimientoStock.ENTRADA, MovimientoStock.SALIDA])
    cantidad = random.randint(1, 5)
    MovimientoStock.objects.create(
        producto=producto,
        tipo=tipo,
        cantidad=cantidad,
        usuario=random.choice([admin, vendedor]),
    )
    if tipo == MovimientoStock.SALIDA:
        Venta.objects.create(
            producto=producto,
            cantidad=cantidad,
            total=producto.precio * cantidad,
            vendido_por=vendedor,
        )

print("💰 Movimientos y ventas generadas.")

# ===============================
# 📅 RESERVAS
# ===============================
for _ in range(20):
    producto = random.choice(productos)
    dias = random.randint(1, 10)
    Reserva.objects.create(
        producto=producto,
        cliente_nombre=f"Cliente_{random.randint(100,999)}",
        cliente_email="cliente@mundo_cartas.cl",
        cantidad=random.randint(1, 3),
        fecha_vencimiento=timezone.now().date() + timedelta(days=dias),
        estado=random.choice(["PENDIENTE", "CONFIRMADA", "CANCELADA"]),
        creado_por=vendedor
    )
print("📑 Reservas creadas.")

# ===============================
# 🚨 ALERTAS AUTOMÁTICAS
# ===============================
for p in productos:
    if p.stock_actual == 0:
        Alerta.objects.create(tipo="SIN_STOCK", mensaje=f"{p.nombre} está sin stock", nivel="danger")
    elif p.stock_actual <= p.stock_minimo:
        Alerta.objects.create(tipo="BAJO_STOCK", mensaje=f"{p.nombre} tiene bajo stock ({p.stock_actual})", nivel="warning")

for r in Reserva.objects.filter(fecha_vencimiento__lte=timezone.now().date() + timedelta(days=2)):
    Alerta.objects.create(tipo="RESERVA_VENCER", mensaje=f"La reserva de {r.producto.nombre} vence pronto.", nivel="info")

print("🚨 Alertas generadas.")
print("✅ Datos demo completamente cargados.")

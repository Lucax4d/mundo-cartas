import os
import django
from decimal import Decimal
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mundo_cartas.settings')
django.setup()

from inventario.models import Categoria, Subcategoria, Producto

# === Categorías principales ===
categorias = {
    "Pokémon TCG": ["Cartas individuales", "Sobres", "Accesorios"],
    "Magic: The Gathering": ["Cartas", "Boosters", "Accesorios"],
    "Yu-Gi-Oh!": ["Cartas", "Decks", "Accesorios"],
    "Digimon Card Game": ["Cartas", "Decks", "Accesorios"],
    "One Piece Card Game": ["Cartas", "Cajas", "Accesorios"],
    "Accesorios": ["Protectores", "Tapetes", "Portadecks"]
}

# === Productos de ejemplo ===
productos = [
    ("Charizard VSTAR", "Carta rara de fuego", "Pokémon TCG", "Cartas individuales", Decimal("18990")),
    ("Mew ex", "Carta especial de colección", "Pokémon TCG", "Cartas individuales", Decimal("14990")),
    ("Booster Scarlet & Violet", "Sobre con 10 cartas al azar", "Pokémon TCG", "Sobres", Decimal("5990")),
    ("Pikachu Deck Box", "Caja protectora temática Pikachu", "Pokémon TCG", "Accesorios", Decimal("7990")),
    ("Playmat Legendary Birds", "Tapete de juego con diseño Articuno, Zapdos y Moltres", "Pokémon TCG", "Accesorios", Decimal("12990")),

    ("Black Lotus", "Reimpresión conmemorativa (no jugable)", "Magic: The Gathering", "Cartas", Decimal("99990")),
    ("Liliana of the Veil", "Carta de planeswalker icónica", "Magic: The Gathering", "Cartas", Decimal("21990")),
    ("Commander Masters Booster", "Sobre premium edición limitada", "Magic: The Gathering", "Boosters", Decimal("13990")),
    ("MTG Deck Box", "Caja protectora con logo MTG", "Magic: The Gathering", "Accesorios", Decimal("6990")),
    ("Mana Symbol Sleeves", "Protectores con símbolos de maná", "Magic: The Gathering", "Accesorios", Decimal("5990")),

    ("Dark Magician", "Carta clásica del mago oscuro", "Yu-Gi-Oh!", "Cartas", Decimal("9990")),
    ("Blue-Eyes White Dragon", "Carta legendaria de dragón blanco", "Yu-Gi-Oh!", "Cartas", Decimal("12990")),
    ("Structure Deck Kaiba", "Mazo temático con estrategia clásica", "Yu-Gi-Oh!", "Decks", Decimal("15990")),
    ("Yugi Sleeves", "Protectores con diseño Yugi", "Yu-Gi-Oh!", "Accesorios", Decimal("6990")),
    ("Field Center Kaiba Corp", "Marcador de campo metálico", "Yu-Gi-Oh!", "Accesorios", Decimal("4990")),

    ("Agumon", "Carta protagonista del anime", "Digimon Card Game", "Cartas", Decimal("4990")),
    ("WarGreymon", "Carta de nivel mega", "Digimon Card Game", "Cartas", Decimal("8990")),
    ("Starter Deck Gaia Red", "Mazo inicial con temática de fuego", "Digimon Card Game", "Decks", Decimal("13990")),
    ("Tapete Digimon Adventure", "Tapete con diseño clásico", "Digimon Card Game", "Accesorios", Decimal("10990")),
    ("Sleeves Digi-Eggs", "Protectores con huevos Digimon", "Digimon Card Game", "Accesorios", Decimal("6990")),

    ("Luffy Leader", "Carta del capitán de los Mugiwara", "One Piece Card Game", "Cartas", Decimal("7990")),
    ("Zoro SR", "Carta de super rara edición limitada", "One Piece Card Game", "Cartas", Decimal("9990")),
    ("Booster Romance Dawn", "Sobre con 12 cartas", "One Piece Card Game", "Cajas", Decimal("6990")),
    ("Playmat One Piece", "Tapete de goma con tripulación completa", "One Piece Card Game", "Accesorios", Decimal("12990")),
    ("Sleeves Straw Hats", "Protectores edición Luffy", "One Piece Card Game", "Accesorios", Decimal("5990")),

    ("Ultra Pro Sleeves (100u)", "Protectores transparentes premium", "Accesorios", "Protectores", Decimal("6990")),
    ("Dragon Shield Matte Red", "Protectores texturizados rojos (100u)", "Accesorios", "Protectores", Decimal("9990")),
    ("Tapete Ultra Pro XL", "Tapete extendido de 60cm", "Accesorios", "Tapetes", Decimal("13990")),
    ("Portadeck Acrílico", "Caja rígida para 100 cartas", "Accesorios", "Portadecks", Decimal("7990")),
    ("Toploader Pack (25u)", "Protectores rígidos para cartas raras", "Accesorios", "Protectores", Decimal("4990")),
]

# Duplicamos productos aleatoriamente hasta 50
while len(productos) < 50:
    nombre, desc, cat, sub, precio = random.choice(productos)
    productos.append((f"{nombre} - Var {random.randint(1,9)}", desc, cat, sub, precio + Decimal(random.randint(-1000, 2000))))

# === Inserción en la base de datos ===
for cat_nombre, subs in categorias.items():
    cat, _ = Categoria.objects.get_or_create(nombre=cat_nombre)
    for sub_nombre in subs:
        Subcategoria.objects.get_or_create(nombre=sub_nombre, categoria=cat)

for i, (nombre, desc, cat_nombre, sub_nombre, precio) in enumerate(productos, start=1):
    categoria = Categoria.objects.get(nombre=cat_nombre)
    subcategoria = Subcategoria.objects.get(nombre=sub_nombre, categoria=categoria)
    Producto.objects.get_or_create(
        codigo=f"PRD{i:03}",
        defaults={
            "nombre": nombre,
            "descripcion": desc,
            "categoria": categoria,
            "subcategoria": subcategoria,
            "precio": precio,
            "stock_actual": random.randint(0, 30),
            "stock_minimo": random.randint(1, 5),
            "activo": True,
            "destacado": random.choice([True, False]),
        }
    )

print(" 50 productos cargados con éxito.")

from inventario.models import Producto

# Diccionario con códigos y nombres de archivos dentro de /media/productos/
asignaciones = {
    "BLA461": "productos/black_lotus.jpg",
    "BLU355": "productos/blue_eyes_white_dragon.jpg",
    "RED429": "productos/red_eyes_black_dragon.jpg",
    "DAR327": "productos/dark_magician.jpg",
    "PIK284": "productos/pikachu_vmax.jpg",
    "CHA746": "productos/charizard_vstar.jpg",
    "MEW316": "productos/mew_ex.jpg",
    "ISL686": "productos/island_foil.jpg",
    "FUN266": "productos/fundas_dragon_shield.jpg",
    "DEC327": "productos/deck_box_ultra_pro.jpg",
    "MAT941": "productos/mat_eevee_edition.jpg",
    "CAT217": "productos/catan_plus.jpg",
    "CAR837": "productos/carcassonne.jpg",
    "DIX604": "productos/dixit_original.jpg",
    "BOO626": "productos/booster_scarlet_violet.jpg",
    "BOO846": "productos/booster_legacy_pack.jpg",
}

actualizados = 0
for codigo, ruta in asignaciones.items():
    try:
        producto = Producto.objects.get(codigo=codigo)
        producto.imagen = ruta
        producto.save()
        actualizados += 1
        print(f"✅ {producto.nombre} → {ruta}")
    except Producto.DoesNotExist:
        print(f" No se encontró producto con código {codigo}")

print(f"\n🔄 Total actualizados: {actualizados}/{len(asignaciones)}")

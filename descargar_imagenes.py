import os
import urllib.request

os.makedirs("media/productos", exist_ok=True)

imagenes = {
    # --- Pokémon ---
    "charizard_vstar.jpg": "https://assets.pokemon.com/assets/cms2/img/cards/web/SWSH12/SWSH12_EN_174.png",
    "mew_ex.jpg": "https://assets.pokemon.com/assets/cms2/img/cards/web/SVP/SVP_EN_SVMEWEX_001.png",
    "booster_scarlet.jpg": "https://assets.pokemon.com/assets/cms2/img/trading-card-game/_tiles/scarlet-violet/packart/scarlet-violet-booster-3-en.png",
    "pikachu_box.jpg": "https://assets.pokemon.com/assets/cms2/img/trading-card-game/_tiles/celebrations/celebrations-etb-169-en.png",
    "playmat_birds.jpg": "https://assets.pokemon.com/assets/cms2/img/trading-card-game/_tiles/team-instinct-playmat-2-en.jpg",

    # --- Magic ---
    "black_lotus.jpg": "https://media.magic.wizards.com/images/featured/BL3_Black_Lotus.jpg",
    "liliana_veil.jpg": "https://cdn1.mtggoldfish.com/images/gf/Liliana-of-the-Veil-UMA-2.png",
    "commander_booster.jpg": "https://media.magic.wizards.com/images/featured/CMM_Booster_Pack.jpg",
    "mtg_deckbox.jpg": "https://cdn.shopify.com/s/files/1/0747/3829/products/156912_1024x1024.jpg",
    "mana_sleeves.jpg": "https://cdn.shopify.com/s/files/1/0269/9287/1503/products/UPMTG-IconicManaSleevesFront.jpg",

    # --- Yu-Gi-Oh! ---
    "dark_magician.jpg": "https://images.ygoprodeck.com/images/cards/46986414.jpg",
    "blue_eyes.jpg": "https://images.ygoprodeck.com/images/cards/89631139.jpg",
    "kaiba_deck.jpg": "https://images.ygoprodeck.com/images/products/SDKS-EN.png",
    "yugi_sleeves.jpg": "https://cdn.shopify.com/s/files/1/0630/8503/7519/products/707618.jpg",
    "field_center.jpg": "https://m.media-amazon.com/images/I/71KDs6r8jXL._AC_SL1500_.jpg",

    # --- Digimon ---
    "agumon.jpg": "https://product-images.tcgplayer.com/fit-in/437x437/230754.jpg",
    "wargreymon.jpg": "https://product-images.tcgplayer.com/fit-in/437x437/238356.jpg",
    "gaia_red.jpg": "https://m.media-amazon.com/images/I/61xD81qMhtL._AC_SL1000_.jpg",
    "digimon_playmat.jpg": "https://product-images.tcgplayer.com/fit-in/437x437/241351.jpg",
    "digi_sleeves.jpg": "https://product-images.tcgplayer.com/fit-in/437x437/230470.jpg",

    # --- One Piece ---
    "luffy_leader.jpg": "https://product-images.tcgplayer.com/fit-in/437x437/545408.jpg",
    "zoro_sr.jpg": "https://product-images.tcgplayer.com/fit-in/437x437/544316.jpg",
    "romance_dawn.jpg": "https://product-images.tcgplayer.com/fit-in/437x437/544400.jpg",
    "playmat_onepiece.jpg": "https://product-images.tcgplayer.com/fit-in/437x437/550070.jpg",
    "sleeves_onepiece.jpg": "https://product-images.tcgplayer.com/fit-in/437x437/548199.jpg",

    # --- Accesorios ---
    "ultrapro_sleeves.jpg": "https://m.media-amazon.com/images/I/71xq9dUys5L._AC_SL1500_.jpg",
    "dragonshield_red.jpg": "https://m.media-amazon.com/images/I/71AR5W8qY1L._AC_SL1500_.jpg",
    "tapete_ultra.jpg": "https://m.media-amazon.com/images/I/71oDaI83d8L._AC_SL1500_.jpg",
    "portadeck_acrilico.jpg": "https://m.media-amazon.com/images/I/61vG7DqaHGL._AC_SL1500_.jpg",
    "toploader_pack.jpg": "https://m.media-amazon.com/images/I/61ZwTtNWhxL._AC_SL1500_.jpg",
}

errores = []
for nombre, url in imagenes.items():
    destino = f"media/productos/{nombre}"
    try:
        print(f"⬇️  Descargando {nombre}...")
        urllib.request.urlretrieve(url, destino)
    except Exception as e:
        print(f"❌ Error con {nombre}: {e}")
        errores.append(nombre)

print("\n✅ Descarga completa.")
if errores:
    print(" Las siguientes imágenes no se pudieron descargar:", errores)
else:
    print("Todas las imágenes fueron descargadas correctamente.")

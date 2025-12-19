"""
Script de análisis del sistema de proveedores y reabastecimiento
Ejecutar: python analizar_proveedores.py
"""

import os
import sys
from pathlib import Path

# Directorio raíz del proyecto
PROYECTO_DIR = Path(__file__).parent

print("=" * 80)
print("📦 ANÁLISIS DEL SISTEMA DE PROVEEDORES Y REABASTECIMIENTO")
print("=" * 80)
print()

# ============================================================================
# PASO 1: Verificar si existe la app de proveedores
# ============================================================================
print("🔍 Paso 1: Verificando estructura de proveedores...")

apps_posibles = ['proveedores', 'proveedor', 'suppliers', 'compras']
app_proveedores = None

for app in apps_posibles:
    app_dir = PROYECTO_DIR / app
    if app_dir.exists() and app_dir.is_dir():
        app_proveedores = app
        print(f"   ✓ Encontrada app: {app}")
        break

if not app_proveedores:
    print("   ✗ No se encontró app de proveedores")
    print("\n   💡 ¿Cómo se llama tu app de proveedores?")
    print("   Si no existe, necesitas crearla primero:")
    print("   python manage.py startapp proveedores")
else:
    # Analizar archivos de la app
    app_path = PROYECTO_DIR / app_proveedores
    archivos = {
        'models.py': app_path / 'models.py',
        'views.py': app_path / 'views.py',
        'urls.py': app_path / 'urls.py',
        'forms.py': app_path / 'forms.py',
    }
    
    for nombre, ruta in archivos.items():
        if ruta.exists():
            print(f"   ✓ {nombre}")
        else:
            print(f"   ✗ {nombre} (no existe)")

# ============================================================================
# PASO 2: Analizar modelos existentes
# ============================================================================
print("\n📋 Paso 2: Analizando modelos...")

if app_proveedores:
    models_file = PROYECTO_DIR / app_proveedores / 'models.py'
    
    if models_file.exists():
        with open(models_file, 'r', encoding='utf-8') as f:
            contenido = f.read()
        
        # Buscar modelos comunes
        modelos_encontrados = []
        
        if 'class Proveedor' in contenido:
            modelos_encontrados.append('Proveedor')
            print("   ✓ Modelo Proveedor encontrado")
        else:
            print("   ✗ Modelo Proveedor NO encontrado")
        
        if 'class OrdenCompra' in contenido or 'class Orden' in contenido:
            modelos_encontrados.append('OrdenCompra')
            print("   ✓ Modelo OrdenCompra encontrado")
        else:
            print("   ✗ Modelo OrdenCompra NO encontrado")
        
        if 'class Reabastecimiento' in contenido:
            modelos_encontrados.append('Reabastecimiento')
            print("   ✓ Modelo Reabastecimiento encontrado")
        else:
            print("   ✗ Modelo Reabastecimiento NO encontrado")
        
        print(f"\n   📊 Total modelos encontrados: {len(modelos_encontrados)}")
    else:
        print("   ✗ Archivo models.py no existe")

# ============================================================================
# PASO 3: Verificar modelo Producto tiene relación con Proveedor
# ============================================================================
print("\n🔗 Paso 3: Verificando relación Producto-Proveedor...")

inventario_models = PROYECTO_DIR / 'inventario' / 'models.py'

if inventario_models.exists():
    with open(inventario_models, 'r', encoding='utf-8') as f:
        contenido = f.read()
    
    if 'proveedor' in contenido.lower() or 'supplier' in contenido.lower():
        print("   ✓ Producto parece tener relación con Proveedor")
    else:
        print("   ✗ Producto NO tiene relación con Proveedor")
        print("   💡 Necesitarás agregar un campo ForeignKey al modelo Producto")
else:
    print("   ✗ No se encontró inventario/models.py")

# ============================================================================
# PASO 4: Verificar vistas existentes
# ============================================================================
print("\n🎯 Paso 4: Verificando vistas de reabastecimiento...")

if app_proveedores:
    views_file = PROYECTO_DIR / app_proveedores / 'views.py'
    
    if views_file.exists():
        with open(views_file, 'r', encoding='utf-8') as f:
            contenido = f.read()
        
        vistas_necesarias = {
            'reabastecimiento': 'reabastecer' in contenido or 'reabastecimiento' in contenido,
            'proveedores_lista': 'proveedor' in contenido.lower() and 'list' in contenido.lower(),
            'orden_compra': 'orden' in contenido.lower() or 'compra' in contenido.lower(),
        }
        
        for vista, existe in vistas_necesarias.items():
            if existe:
                print(f"   ✓ Vista relacionada con {vista}")
            else:
                print(f"   ✗ Vista de {vista} NO encontrada")
    else:
        print("   ✗ Archivo views.py no existe")

# ============================================================================
# PASO 5: Verificar templates
# ============================================================================
print("\n📄 Paso 5: Verificando templates...")

templates_dirs = [
    PROYECTO_DIR / 'templates' / (app_proveedores or 'proveedores'),
    PROYECTO_DIR / (app_proveedores or 'proveedores') / 'templates' / (app_proveedores or 'proveedores'),
]

templates_encontrados = []

for templates_dir in templates_dirs:
    if templates_dir.exists():
        print(f"   ✓ Directorio de templates: {templates_dir}")
        
        # Listar templates existentes
        for archivo in templates_dir.glob('*.html'):
            templates_encontrados.append(archivo.name)
            print(f"      - {archivo.name}")

if not templates_encontrados:
    print("   ✗ No se encontraron templates de proveedores")

# ============================================================================
# PASO 6: Verificar URLs
# ============================================================================
print("\n🔗 Paso 6: Verificando configuración de URLs...")

if app_proveedores:
    urls_file = PROYECTO_DIR / app_proveedores / 'urls.py'
    
    if urls_file.exists():
        print(f"   ✓ {app_proveedores}/urls.py existe")
    else:
        print(f"   ✗ {app_proveedores}/urls.py NO existe")

# Verificar si está incluido en urls principal
main_urls = PROYECTO_DIR / 'mundo_cartas' / 'urls.py'

if main_urls.exists():
    with open(main_urls, 'r', encoding='utf-8') as f:
        contenido = f.read()
    
    if app_proveedores and f"'{app_proveedores}.urls'" in contenido:
        print(f"   ✓ URLs de {app_proveedores} incluidas en urls principal")
    else:
        print(f"   ✗ URLs de proveedores NO incluidas en urls principal")

# ============================================================================
# PASO 7: Verificar migraciones
# ============================================================================
print("\n💾 Paso 7: Verificando migraciones...")

if app_proveedores:
    migrations_dir = PROYECTO_DIR / app_proveedores / 'migrations'
    
    if migrations_dir.exists():
        migraciones = list(migrations_dir.glob('*.py'))
        migraciones = [m for m in migraciones if m.name != '__init__.py']
        
        if migraciones:
            print(f"   ✓ Encontradas {len(migraciones)} migraciones")
        else:
            print("   ✗ No hay migraciones creadas")
            print("   💡 Ejecuta: python manage.py makemigrations")
    else:
        print("   ✗ Directorio de migraciones no existe")

# ============================================================================
# RESUMEN Y RECOMENDACIONES
# ============================================================================
print("\n" + "=" * 80)
print("📊 RESUMEN Y RECOMENDACIONES")
print("=" * 80)
print()

if app_proveedores:
    print(f"✅ App encontrada: {app_proveedores}")
    print()
    print("📝 Próximos pasos sugeridos:")
    print()
    
    # Lista de tareas pendientes
    tareas = []
    
    if not (PROYECTO_DIR / app_proveedores / 'models.py').exists():
        tareas.append("1. Crear models.py con los modelos Proveedor y OrdenCompra")
    
    if not (PROYECTO_DIR / app_proveedores / 'views.py').exists():
        tareas.append("2. Crear views.py con las vistas de reabastecimiento")
    
    if not (PROYECTO_DIR / app_proveedores / 'urls.py').exists():
        tareas.append("3. Crear urls.py con las rutas necesarias")
    
    if not templates_encontrados:
        tareas.append("4. Crear templates para las vistas de reabastecimiento")
    
    if tareas:
        for tarea in tareas:
            print(f"   {tarea}")
    else:
        print("   ✅ Estructura básica completa")
    
    print()
    print("🎯 Funcionalidades a implementar:")
    print("   • Ver lista de productos con stock bajo")
    print("   • Crear orden de compra a proveedor")
    print("   • Registrar entrada de mercancía")
    print("   • Actualizar stock automáticamente")
    print("   • Historial de reabastecimientos")
    
else:
    print("❌ No se encontró app de proveedores")
    print()
    print("📝 Para empezar, necesitas:")
    print()
    print("1. Crear la app:")
    print("   python manage.py startapp proveedores")
    print()
    print("2. Agregar 'proveedores' a INSTALLED_APPS en settings.py")
    print()
    print("3. Ejecutar el script de nuevo para generar los archivos necesarios")

print()
print("=" * 80)
print("💡 ¿Quieres que genere los archivos necesarios?")
print("   Ejecuta: python generar_sistema_reabastecimiento.py")
print("=" * 80)
print()

# ============================================================================
# PASO 8: Mostrar estructura recomendada
# ============================================================================
print("\n📐 ESTRUCTURA RECOMENDADA:")
print()
print("proveedores/")
print("├── models.py")
print("│   ├── Proveedor (nombre, contacto, email, teléfono)")
print("│   ├── OrdenCompra (proveedor, fecha, estado, total)")
print("│   └── DetalleOrdenCompra (orden, producto, cantidad, precio)")
print("├── views.py")
print("│   ├── productos_bajo_stock()")
print("│   ├── crear_orden_compra()")
print("│   ├── recibir_mercancia()")
print("│   └── historial_reabastecimientos()")
print("├── urls.py")
print("├── forms.py")
print("└── templates/proveedores/")
print("    ├── stock_bajo.html")
print("    ├── orden_compra_form.html")
print("    ├── recibir_mercancia.html")
print("    └── historial.html")
print()

# ============================================================================
# Crear archivo de análisis
# ============================================================================
print("💾 Guardando análisis en analisis_proveedores.txt...")

analisis_file = PROYECTO_DIR / 'analisis_proveedores.txt'

with open(analisis_file, 'w', encoding='utf-8') as f:
    f.write("ANÁLISIS DEL SISTEMA DE PROVEEDORES Y REABASTECIMIENTO\n")
    f.write("=" * 80 + "\n\n")
    f.write(f"App encontrada: {app_proveedores or 'NO ENCONTRADA'}\n")
    f.write(f"Modelos encontrados: {', '.join(modelos_encontrados) if 'modelos_encontrados' in locals() else 'Ninguno'}\n")
    f.write(f"Templates encontrados: {len(templates_encontrados)}\n")
    f.write("\n")
    f.write("Próximos pasos:\n")
    f.write("1. Crear modelos Proveedor y OrdenCompra\n")
    f.write("2. Agregar campo proveedor al modelo Producto\n")
    f.write("3. Crear vistas de reabastecimiento\n")
    f.write("4. Crear templates\n")
    f.write("5. Configurar URLs\n")

print(f"   ✓ Análisis guardado en: {analisis_file}")
print()
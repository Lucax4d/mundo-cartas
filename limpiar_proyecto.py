"""
Script para limpiar archivos basura del proyecto Django
Ejecutar desde la raíz del proyecto: python limpiar_proyecto.py
"""

import os
import shutil
from pathlib import Path

# Directorio raíz de tu proyecto
PROYECTO_DIR = Path(__file__).parent

# Archivos y carpetas a eliminar
ARCHIVOS_BASURA = [
    # Archivos Python compilados
    '**/__pycache__',
    '**/*.pyc',
    '**/*.pyo',
    '**/*.pyd',
    
    # Archivos de caché
    '**/.pytest_cache',
    '**/.coverage',
    '**/htmlcov',
    
    # Archivos de IDE
    '**/.vscode/settings.json.bak',
    '**/.idea',
    '**/*.swp',
    '**/*.swo',
    '**/*~',
    
    # Archivos temporales
    '**/tmp',
    '**/temp',
    '**/*.tmp',
    '**/*.log',
    
    # Archivos de backup
    '**/*_backup.py',
    '**/*.bak',
    '**/views_backup.py',
    
    # Migraciones basura (cuidado!)
    # Descomenta solo si estás seguro
    # '**/migrations/__pycache__',
    
    # Otros
    '**/.DS_Store',
    '**/Thumbs.db',
    '**/desktop.ini',
]

# Extensiones de archivo a eliminar
EXTENSIONES_BASURA = [
    '.pyc',
    '.pyo',
    '.pyd',
    '.log',
    '.tmp',
    '.bak',
    '.swp',
    '.swo',
]

def get_size(path):
    """Obtiene el tamaño de un archivo o directorio"""
    if os.path.isfile(path):
        return os.path.getsize(path)
    
    total = 0
    for dirpath, dirnames, filenames in os.walk(path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if os.path.exists(fp):
                total += os.path.getsize(fp)
    return total

def format_size(bytes):
    """Formatea bytes a formato legible"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes < 1024.0:
            return f"{bytes:.2f} {unit}"
        bytes /= 1024.0
    return f"{bytes:.2f} TB"

def limpiar_proyecto(modo_seco=True):
    """
    Limpia archivos basura del proyecto
    
    Args:
        modo_seco: Si es True, solo muestra lo que se eliminaría sin hacerlo
    """
    print("=" * 80)
    print("🧹 LIMPIADOR DE ARCHIVOS BASURA - PROYECTO DJANGO")
    print("=" * 80)
    print(f"\n📁 Directorio: {PROYECTO_DIR}")
    print(f"🔍 Modo: {'SIMULACIÓN (no se eliminará nada)' if modo_seco else '⚠️  ELIMINACIÓN REAL'}")
    print("\n" + "-" * 80)
    
    archivos_encontrados = []
    directorios_encontrados = []
    espacio_total = 0
    
    # Buscar por patrones
    print("\n🔎 Buscando archivos basura...")
    for patron in ARCHIVOS_BASURA:
        for ruta in PROYECTO_DIR.glob(patron):
            # Ignorar .venv y node_modules
            if '.venv' in str(ruta) or 'node_modules' in str(ruta):
                continue
                
            tamano = get_size(ruta)
            espacio_total += tamano
            
            if ruta.is_dir():
                directorios_encontrados.append((ruta, tamano))
            else:
                archivos_encontrados.append((ruta, tamano))
    
    # Buscar por extensiones
    for ext in EXTENSIONES_BASURA:
        for ruta in PROYECTO_DIR.rglob(f"*{ext}"):
            # Ignorar .venv y node_modules
            if '.venv' in str(ruta) or 'node_modules' in str(ruta):
                continue
            
            if ruta not in [a[0] for a in archivos_encontrados]:
                tamano = get_size(ruta)
                espacio_total += tamano
                archivos_encontrados.append((ruta, tamano))
    
    # Mostrar resultados
    print(f"\n📊 RESUMEN:")
    print(f"   Directorios encontrados: {len(directorios_encontrados)}")
    print(f"   Archivos encontrados: {len(archivos_encontrados)}")
    print(f"   Espacio a liberar: {format_size(espacio_total)}")
    
    if len(directorios_encontrados) == 0 and len(archivos_encontrados) == 0:
        print("\n✅ ¡Proyecto limpio! No hay archivos basura.")
        return
    
    # Listar directorios
    if directorios_encontrados:
        print(f"\n📂 DIRECTORIOS A ELIMINAR ({len(directorios_encontrados)}):")
        for ruta, tamano in sorted(directorios_encontrados, key=lambda x: x[1], reverse=True)[:20]:
            ruta_relativa = ruta.relative_to(PROYECTO_DIR)
            print(f"   [{format_size(tamano):>10}] {ruta_relativa}")
        
        if len(directorios_encontrados) > 20:
            print(f"   ... y {len(directorios_encontrados) - 20} más")
    
    # Listar archivos (top 30)
    if archivos_encontrados:
        print(f"\n📄 ARCHIVOS A ELIMINAR (mostrando top 30 de {len(archivos_encontrados)}):")
        for ruta, tamano in sorted(archivos_encontrados, key=lambda x: x[1], reverse=True)[:30]:
            ruta_relativa = ruta.relative_to(PROYECTO_DIR)
            print(f"   [{format_size(tamano):>10}] {ruta_relativa}")
        
        if len(archivos_encontrados) > 30:
            print(f"   ... y {len(archivos_encontrados) - 30} más")
    
    # Eliminar si no es modo seco
    if not modo_seco:
        print("\n" + "=" * 80)
        confirmacion = input("⚠️  ¿Estás seguro de eliminar estos archivos? (escribe 'SI' para confirmar): ")
        
        if confirmacion.upper() != 'SI':
            print("❌ Operación cancelada.")
            return
        
        print("\n🗑️  Eliminando archivos...")
        eliminados = 0
        errores = 0
        
        # Eliminar directorios
        for ruta, _ in directorios_encontrados:
            try:
                shutil.rmtree(ruta)
                eliminados += 1
                print(f"   ✓ {ruta.relative_to(PROYECTO_DIR)}")
            except Exception as e:
                errores += 1
                print(f"   ✗ Error al eliminar {ruta.relative_to(PROYECTO_DIR)}: {e}")
        
        # Eliminar archivos
        for ruta, _ in archivos_encontrados:
            try:
                ruta.unlink()
                eliminados += 1
            except Exception as e:
                errores += 1
                print(f"   ✗ Error al eliminar {ruta.relative_to(PROYECTO_DIR)}: {e}")
        
        print(f"\n✅ Proceso completado:")
        print(f"   Elementos eliminados: {eliminados}")
        print(f"   Errores: {errores}")
        print(f"   Espacio liberado: {format_size(espacio_total)}")
    else:
        print("\n💡 TIP: Para eliminar realmente, ejecuta:")
        print("   python limpiar_proyecto.py --ejecutar")
    
    print("\n" + "=" * 80)

def menu_interactivo():
    """Menú interactivo para seleccionar qué limpiar"""
    print("\n" + "=" * 80)
    print("OPCIONES DE LIMPIEZA")
    print("=" * 80)
    print("1. Ver archivos a eliminar (SIMULACIÓN)")
    print("2. Eliminar archivos (REAL)")
    print("3. Limpiar solo __pycache__")
    print("4. Limpiar solo archivos .log")
    print("5. Limpiar solo archivos *_backup.py")
    print("6. Salir")
    print("=" * 80)
    
    opcion = input("\nSelecciona una opción (1-6): ").strip()
    
    if opcion == "1":
        limpiar_proyecto(modo_seco=True)
    elif opcion == "2":
        limpiar_proyecto(modo_seco=False)
    elif opcion == "3":
        limpiar_pycache()
    elif opcion == "4":
        limpiar_logs()
    elif opcion == "5":
        limpiar_backups()
    elif opcion == "6":
        print("\n👋 ¡Hasta luego!")
        return
    else:
        print("\n❌ Opción inválida")

def limpiar_pycache():
    """Limpia solo carpetas __pycache__"""
    print("\n🗑️  Limpiando carpetas __pycache__...")
    count = 0
    for ruta in PROYECTO_DIR.rglob('__pycache__'):
        if '.venv' not in str(ruta):
            try:
                shutil.rmtree(ruta)
                count += 1
                print(f"   ✓ {ruta.relative_to(PROYECTO_DIR)}")
            except Exception as e:
                print(f"   ✗ Error: {e}")
    print(f"\n✅ Eliminadas {count} carpetas __pycache__")

def limpiar_logs():
    """Limpia solo archivos .log"""
    print("\n🗑️  Limpiando archivos .log...")
    count = 0
    for ruta in PROYECTO_DIR.rglob('*.log'):
        if '.venv' not in str(ruta):
            try:
                ruta.unlink()
                count += 1
                print(f"   ✓ {ruta.relative_to(PROYECTO_DIR)}")
            except Exception as e:
                print(f"   ✗ Error: {e}")
    print(f"\n✅ Eliminados {count} archivos .log")

def limpiar_backups():
    """Limpia archivos de backup"""
    print("\n🗑️  Limpiando archivos de backup...")
    count = 0
    patrones = ['*_backup.py', '*.bak', '*~']
    for patron in patrones:
        for ruta in PROYECTO_DIR.rglob(patron):
            if '.venv' not in str(ruta):
                try:
                    ruta.unlink()
                    count += 1
                    print(f"   ✓ {ruta.relative_to(PROYECTO_DIR)}")
                except Exception as e:
                    print(f"   ✗ Error: {e}")
    print(f"\n✅ Eliminados {count} archivos de backup")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--ejecutar':
        limpiar_proyecto(modo_seco=False)
    elif len(sys.argv) > 1 and sys.argv[1] == '--menu':
        menu_interactivo()
    else:
        # Por defecto, modo simulación
        limpiar_proyecto(modo_seco=True)
        print("\n💡 COMANDOS DISPONIBLES:")
        print("   python limpiar_proyecto.py            # Ver qué se eliminaría (simulación)")
        print("   python limpiar_proyecto.py --ejecutar # Eliminar archivos (real)")
        print("   python limpiar_proyecto.py --menu     # Menú interactivo")
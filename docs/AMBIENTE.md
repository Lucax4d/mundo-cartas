
# 3.1.4.7 Configuración del entorno de trabajo (local + PythonAnywhere)

## 1. Entorno local (Windows)

1. Instalar Python 3.12 (o versión estable similar).
2. Crear carpeta del proyecto y clonar / copiar este código.
3. En PowerShell:

```bash
cd mundo_cartas_project
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
````

4. Aplicar migraciones y crear superusuario:

```bash
python manage.py migrate
python manage.py createsuperuser
```

5. Ejecutar servidor:

```bash
python manage.py runserver
```

6. Ingresar a `http://127.0.0.1:8000/` y probar:

   * Login y autenticación de usuarios
   * Dashboard administrativo
   * Gestión de productos y proveedores
   * Inventario con control de stock mínimo y crítico
   * Carrito de compras con múltiples productos
   * Flujo completo de ventas y pedidos

## 2. Variables de entorno (seguridad básica)

En producción, definir:

* `DJANGO_SECRET_KEY`
* `DJANGO_DEBUG=False`
* `DJANGO_ALLOWED_HOSTS=mi_dominio.pythonanywhere.com`
* Parámetros de base de datos si usas MySQL u otro motor.
* Variables asociadas a la integración de pagos (Webpay), cuando corresponda.

## 3. Despliegue en PythonAnywhere (resumen)

1. Crear cuenta en PythonAnywhere.
2. Subir el proyecto (por Git o ZIP).
3. Crear un **Virtualenv** en PythonAnywhere e instalar `requirements.txt`.
4. Crear una Web App de tipo **Django** y apuntar el código al archivo `mundo_cartas/wsgi.py`.
5. Configurar la variable `DJANGO_SETTINGS_MODULE=mundo_cartas.settings`.
6. Configurar ruta de `static` (`/static/` → carpeta `staticfiles`) y ejecutar:

```bash
python manage.py collectstatic
```

7. Probar la URL pública del sistema, validando:

   * Acceso de usuarios
   * Visualización del catálogo de productos
   * Funcionamiento del carrito de compras
   * Registro de pedidos y ventas
   * Acceso al panel administrativo

Con esto se cumple la configuración de un entorno funcional, seguro y documentado paso a paso.

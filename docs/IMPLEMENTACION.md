# 3.1.4.8 Documentación de la implementación

## Arquitectura general

- Proyecto Django: `mundo_cartas`
- App 1: `usuarios`
  - Modelo `Usuario` (extiende `AbstractUser`) con campo `rol` (Administrador / Cliente).
- App 2: `productos`
  - Modelos:
    - `Proveedor`
    - `Categoria`, `Subcategoria`
    - `Producto` (asociado a proveedor)
- App 3: `inventario`
  - Modelos:
    - `MovimientoStock`
    - Control de stock por producto
    - Stock mínimo y stock crítico
    - `AlertaStock`
- App 4: `carrito`
  - Modelos:
    - `Carrito`
    - `ItemCarrito` (relación muchos a uno con productos)
- App 5: `pedidos`
  - Modelos:
    - `Pedido`
    - `DetallePedido` (múltiples productos por pedido)
- App 6: `pagos`
  - Integración del flujo de pago mediante Webpay

## Relación con las historias de usuario

- Autenticación y gestión de roles (HU-01, HU-05–HU-09)
- Dashboard administrativo con métricas y accesos rápidos (HU-03, HU-04)
- Gestión de productos y proveedores (HU-10–HU-13)
- Gestión de inventario con control de stock mínimo y crítico (HU-14–HU-18)
- Búsqueda y filtrado de productos en el catálogo (HU-19, HU-20)
- Carrito de compras con múltiples productos (HU-21–HU-23)
- Generación de pedidos y ventas con múltiples productos (HU-24–HU-26)
- Integración de pago en una sola transacción mediante Webpay (HU-27)
- Historial de compras para usuarios y consulta administrativa (HU-28, HU-29)
- Alertas visuales por bajo stock (HU-30, HU-31)

## Seguridad (3.1.3.5)

- Uso del sistema de autenticación y autorización nativo de Django.
- Implementación de `LoginRequiredMixin` y decorador `@login_required`.
- Restricción de vistas administrativas según `rol=ADMIN`.
- Protección CSRF activada por defecto.
- Validación de datos mediante formularios (`forms.py`) y validaciones a nivel de modelo.
- Uso de variables de entorno para:
  - `DJANGO_SECRET_KEY`
  - `DJANGO_DEBUG`
  - `DJANGO_ALLOWED_HOSTS`
- Separación de lógica de negocio entre vistas, servicios y modelos.

## Base de datos (3.1.3 y 3.1.4)

- Modelo de base de datos normalizado con relaciones `ForeignKey` y `Many-to-one`.
- Relación uno a muchos entre:
  - Pedido y detalle de pedido
  - Carrito e ítems del carrito
- Asociación directa de productos con proveedores.
- Índices en campos utilizados para búsqueda (`codigo`, `nombre`, `categoria`).
- Uso de restricciones de unicidad para evitar duplicados (`unique_together`).
- Estructura preparada para migrar fácilmente a MySQL o PostgreSQL en producción.

# Mundo Cartas – Proyecto Django

Proyecto desarrollado en **Django** para la gestión de **inventario, stock, reservas, ventas y estadísticas** de una tienda especializada en cartas y juegos de mesa.

El sistema permite administrar productos, controlar el stock disponible, gestionar reservas y ventas, y visualizar información relevante para la toma de decisiones.

---

## Apps

- **`usuarios`**
  - Autenticación de usuarios.
  - Gestión de roles (**Administrador / Vendedor / Cliente**).
  - CRUD básico de usuarios.
  - Control de acceso a funcionalidades según rol.

- **`proveedores`**
  - Gestión de proveedores.
  - Registro de datos de contacto y estado del proveedor.
  - Asociación de proveedores con productos.
  - Apoyo al control de abastecimiento.

- **`productos`**
  - Gestión de productos y categorías.
  - Asociación de productos con proveedores.
  - Búsqueda y filtrado de productos.

- **`stock`**
  - Control centralizado de stock por producto.
  - Definición de stock mínimo y stock crítico.
  - Actualización automática de stock según ventas y reservas.
  - Integración con alertas visuales.

- **`inventario`**
  - Registro de movimientos de stock (entradas y salidas).
  - Historial de movimientos.
  - Apoyo al control operativo del inventario.

- **`carrito`**
  - Carrito de compras con soporte para múltiples productos.
  - Modificación y eliminación de productos del carrito.
  - Cálculo automático de totales.

- **`pedidos`**
  - Registro de pedidos y ventas.
  - Relación pedido–productos (detalle de pedido).
  - Historial de compras para usuarios y vista administrativa.

- **`pagos`**
  - Gestión del flujo de pago.
  - Integración del proceso de pago mediante **Webpay**.
  - Confirmación y registro del estado de la transacción.

---

## Documentación

Revisa la carpeta **`docs/`** para acceder a:

- Configuración del entorno local y despliegue en **PythonAnywhere**.
- Documentación de la implementación y arquitectura del sistema.
- Plan de pruebas, resultados obtenidos y recomendaciones.
- Estructura sugerida para el informe final del proyecto.

---

## Tecnologías utilizadas

- Python  
- Django  
- HTML / CSS  
- Bootstrap  
- SQLite / MySQL (según entorno)

---

## Estado del proyecto

Proyecto funcional con las principales historias de usuario implementadas, incluyendo gestión de proveedores, control de stock, inventario, ventas y pagos, junto con documentación completa para su despliegue y evaluación académica.

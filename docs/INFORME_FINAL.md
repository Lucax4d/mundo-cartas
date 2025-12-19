# 3.1.6.15 – Informe final del proyecto

Este archivo corresponde al **informe final del proyecto**, incorporando las **funcionalidades nuevas y mejoradas** implementadas durante la etapa final de desarrollo del sistema.

---

## 1. Portada

* **Nombre del proyecto:** Mundo Cartas
* **Alumno:** Lucas Poo
* **Asignatura:** Proyecto Integrado
* **Docente:** Valery Rodriguez
* **Fecha:** 18-12-25

---

## 2. Introducción

El proyecto **Mundo Cartas** surge como respuesta a la necesidad de contar con un sistema digital que permita la gestión eficiente de productos, inventario y ventas de una tienda especializada en cartas y productos relacionados. Inicialmente, el negocio enfrentaba dificultades en el control de stock, registro de ventas y seguimiento de pedidos, lo que generaba errores operativos y una experiencia limitada para los clientes.

El objetivo principal del sistema es **automatizar y optimizar los procesos de venta e inventario**, permitiendo a los usuarios clientes navegar por un catálogo digital, realizar compras en línea y consultar su historial, mientras que los administradores pueden gestionar productos, proveedores, stock y pedidos de forma centralizada y segura.

---

## 3. Descripción de la solución

### 3.1 Arquitectura del sistema

El sistema fue desarrollado utilizando el framework **Django**, siguiendo una arquitectura modular basada en aplicaciones independientes, lo que facilita la escalabilidad y el mantenimiento. Las principales apps del proyecto son:

* **Productos:** Gestión de productos, categorías y proveedores.
* **Inventario:** Control de stock por producto, incluyendo stock mínimo y crítico.
* **Carrito:** Manejo de carrito de compras con soporte para múltiples productos.
* **Pedidos/Ventas:** Registro de ventas y pedidos realizados por los usuarios.
* **Usuarios:** Autenticación, autorización y perfiles de usuario.
* **Pagos:** Integración del proceso de pago mediante Webpay.

La base de datos relacional permite una correcta normalización de la información y asegura la integridad de los datos.

### 3.2 Interfaces principales

Las interfaces desarrolladas incluyen:

* **Login y registro de usuarios:** Acceso seguro al sistema.
* **Catálogo de productos:** Vista para clientes con búsqueda y filtrado.
* **Carrito de compras:** Permite agregar, modificar y eliminar múltiples productos.
* **Panel de administración:** Gestión de productos, proveedores, stock y pedidos.
* **Historial de compras:** Visualización de pedidos realizados por el usuario y consulta administrativa.

### 3.3 Tecnologías utilizadas

* **Lenguaje:** Python
* **Framework:** Django
* **Frontend:** HTML, CSS, Bootstrap
* **Base de datos:** SQLite / PostgreSQL (según entorno)
* **Plataforma de despliegue:** PythonAnywhere

---

## 4. Configuración del entorno

La configuración del entorno se detalla en el archivo `AMBIENTE.md`, donde se describen los pasos para la instalación del entorno local, dependencias del proyecto y configuración del servidor en PythonAnywhere. Se incluyen capturas del entorno de desarrollo, ejecución del servidor local y despliegue en producción.

---

## 5. Implementación

Durante la implementación se priorizaron los siguientes aspectos:

### 5.1 Seguridad

* Uso del sistema de autenticación de Django.
* Control de acceso por roles (administrador y cliente).
* Protección de vistas críticas mediante login requerido.

### 5.2 Base de datos

* Modelos normalizados para productos, proveedores, pedidos y detalles de pedido.
* Relación uno a muchos entre pedidos y productos, permitiendo múltiples productos por venta.
* Manejo de stock individual por producto, incluyendo niveles mínimo y crítico.

### 5.3 Cumplimiento de historias de usuario

El sistema cumple con las historias de usuario definidas, destacando las mejoras implementadas:

* Asociación correcta de productos con proveedores.
* Organización de templates por aplicación para mayor orden.
* Búsqueda y filtrado de productos.
* Vista de catálogo para clientes.
* Carrito con soporte para múltiples productos.
* Pago único por transacción mediante Webpay.
* Consulta de historial de pedidos para usuarios y administradores.

---

## 6. Pruebas

Las pruebas descritas en `PRUEBAS.md` y `RESULTADOS.md` validan el correcto funcionamiento del sistema.

### 6.1 Casos de prueba

* Registro e inicio de sesión de usuarios.
* Agregar productos al carrito.
* Validación de stock disponible.
* Generación de pedidos con múltiples productos.
* Registro del pago y actualización del inventario.

### 6.2 Resultados

Los resultados obtenidos fueron satisfactorios, cumpliendo con el comportamiento esperado del sistema en la mayoría de los casos.

### 6.3 Discrepancias

Se detectaron discrepancias menores relacionadas con validaciones de stock en escenarios extremos, las cuales fueron corregidas durante la fase final del proyecto.

---

## 7. Recomendaciones y trabajo futuro

Como trabajo futuro se recomienda:

* Implementar reportes estadísticos avanzados de ventas.
* Agregar notificaciones automáticas por bajo stock.
* Mejorar la experiencia de usuario en dispositivos móviles.
* Integrar nuevos métodos de pago.

---

## 8. Conclusiones

El desarrollo del proyecto **Mundo Cartas** permitió aplicar de manera práctica los conocimientos adquiridos en la asignatura, enfrentando desafíos reales relacionados con el diseño de sistemas, gestión de bases de datos y seguridad. La incorporación de nuevas funcionalidades, como el carrito con múltiples productos, el control detallado de stock y la integración de pagos, representó un avance significativo respecto a la versión inicial del sistema.

A nivel personal, el proyecto fortaleció habilidades en el uso de Django, estructuración de aplicaciones y resolución de problemas, logrando como resultado un sistema funcional, escalable y alineado con los objetivos del negocio.

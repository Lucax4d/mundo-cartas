# 3.1.5.9 Plan de pruebas – Mundo Cartas

## Objetivo

Validar que el sistema cumple con los casos de uso principales del negocio definidos en las historias de usuario, considerando las funcionalidades nuevas y mejoradas del sistema Mundo Cartas.

## Tipos de pruebas

- Pruebas funcionales (navegación, formularios y vistas).
- Pruebas de integración (flujo carrito → pedido → pago).
- Pruebas de borde (stock en 0, stock crítico, reservas vencidas).
- Pruebas de seguridad básica (acceso según rol).
- Pruebas de estrés simple (múltiples productos agregados al carrito y múltiples ventas).

## Casos de prueba (ejemplos)

1. **Login válido (HU-01)**
   - Dado un usuario registrado,
   - Cuando ingresa usuario y contraseña correctos,
   - Entonces accede al dashboard correspondiente a su rol.

2. **Creación de producto con proveedor (HU-11)**
   - Ingresar todos los campos obligatorios del producto.
   - Asociar un proveedor existente.
   - Verificar que el producto aparece en la lista y queda correctamente relacionado.

3. **Registro de entrada de stock (HU-13)**
   - Seleccionar un producto existente.
   - Registrar una entrada de stock.
   - Confirmar que el `stock_actual` aumenta y se genera un `MovimientoStock`.

4. **Validación de stock mínimo y crítico (HU-15)**
   - Disminuir stock hasta valores bajos.
   - Verificar que el sistema genera alertas visuales cuando corresponde.

5. **Agregar múltiples productos al carrito (HU-21)**
   - Seleccionar más de un producto.
   - Agregarlos al carrito.
   - Confirmar que los productos se listan correctamente con sus cantidades.

6. **Generación de pedido con múltiples productos (HU-24)**
   - Confirmar el carrito.
   - Verificar que se crea un pedido con varios detalles asociados.

7. **Proceso de pago mediante Webpay (HU-27)**
   - Iniciar el pago del pedido.
   - Confirmar respuesta exitosa de Webpay.
   - Validar que el pedido cambia a estado PAGADO.

8. **Actualización automática de inventario tras la venta (HU-14)**
   - Finalizar una venta.
   - Confirmar que el stock disminuye correctamente y se registra el movimiento.

9. **Visualización del historial de compras (HU-28)**
   - Acceder como usuario cliente.
   - Verificar que se muestran los pedidos realizados.

10. **Consulta administrativa de pedidos (HU-29)**
    - Acceder como administrador.
    - Verificar la visualización de todos los pedidos y su estado.

11. **Exportación de datos (HU-26)**
    - Ejecutar exportación de pedidos o reservas en CSV.
    - Verificar que el archivo contiene las columnas esperadas.

12. **Estadísticas y reportes (HU-22–HU-24)**
    - Generar ventas y pedidos.
    - Verificar que los gráficos y métricas muestran valores coherentes.

Durante la ejecución de estas pruebas se documentarán los resultados en los archivos `RESULTADOS.md` y `RECOMENDACIONES.md`.

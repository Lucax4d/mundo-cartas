# 3.1.5.10 y 3.1.6.12 – Resultados de pruebas y comparación

Para cada caso de prueba definido en el plan de pruebas se registran los siguientes elementos:

- Caso de prueba
- Resultado esperado
- Resultado obtenido
- ¿Coincide? (Sí/No)
- Observaciones / incidencias

## Registro de resultados

| Caso de prueba | Resultado esperado | Resultado obtenido | Coincide | Observaciones |
|---------------|--------------------|--------------------|----------|---------------|
| Login válido | Acceso al dashboard según rol | Acceso correcto | Sí | - |
| Creación de producto con proveedor | Producto creado y asociado | Asociación correcta | Sí | - |
| Registro de entrada de stock | Aumenta stock y se crea movimiento | Movimiento creado | Sí | - |
| Stock mínimo / crítico | Generar alerta visual | Alerta visible | Sí | - |
| Agregar múltiples productos al carrito | Productos listados correctamente | Funciona correctamente | Sí | - |
| Generar pedido con múltiples productos | Pedido creado con detalles | Pedido generado | Sí | - |
| Pago Webpay exitoso | Pedido en estado PAGADO | Estado actualizado | Sí | - |
| Venta con stock insuficiente | Mostrar mensaje de error | Se permitió vender | No | Falta validación de stock |
| Concurrencia en carrito | Mantener consistencia de stock | Inconsistencia detectada | No | Falta control transaccional |
| Historial de compras | Mostrar pedidos del usuario | Visualización correcta | Sí | - |
| Exportación CSV | Archivo con columnas esperadas | Archivo generado | Sí | - |
| Estadísticas | Valores coherentes | Valores correctos | Sí | - |

## Análisis de discrepancias

Las discrepancias detectadas corresponden principalmente a validaciones de stock y control de concurrencia durante el proceso de venta. Estas incidencias se analizan en detalle en el documento `RECOMENDACIONES.md`, donde se proponen mejoras técnicas para fortalecer la robustez del sistema.

Los casos que coincidieron confirman el correcto funcionamiento de las funcionalidades principales del sistema Mundo Cartas.

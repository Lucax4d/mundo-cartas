# 3.1.6.13 – Recomendaciones basadas en la comparación de resultados

A partir de las discrepancias encontradas en `RESULTADOS.md` se proponen mejoras concretas orientadas a fortalecer la estabilidad, seguridad y experiencia de usuario del sistema Mundo Cartas.

Ejemplos:

- **Validación de stock insuficiente en ventas**
  - Problema: Se permitió vender más unidades de las disponibles.
  - Causa probable: Falta de validación en la vista de confirmación de pedido o en el formulario de salida de stock.
  - Recomendación: Agregar validación de stock a nivel de formulario y modelo, mostrando mensajes de error descriptivos al usuario.

- **Alertas automáticas de stock crítico**
  - Problema: Las alertas solo se generan de forma visual y no preventiva.
  - Causa probable: Ausencia de verificación periódica del stock.
  - Recomendación: Implementar una tarea programada (cron o management command) que revise los niveles de stock y genere alertas automáticas cuando se alcance el stock mínimo o crítico.

- **Gestión de concurrencia en el carrito de compras**
  - Problema: Posible inconsistencia de stock cuando varios usuarios compran el mismo producto simultáneamente.
  - Causa probable: Falta de bloqueo transaccional durante la confirmación del pedido.
  - Recomendación: Implementar transacciones atómicas (`transaction.atomic`) para asegurar la consistencia del inventario.

- **Manejo de errores en el proceso de pago (Webpay)**
  - Problema: El sistema no registra claramente los intentos de pago fallidos.
  - Causa probable: Falta de manejo explícito de estados de pago.
  - Recomendación: Registrar estados de pago (PENDIENTE, FALLIDO, PAGADO) y almacenar logs de respuesta del proveedor de pago.

- **Alertas automáticas de reservas por vencer**
  - Problema: No se genera alerta automática para reservas próximas a vencer.
  - Causa probable: Falta de un proceso programado.
  - Recomendación: Implementar un comando programado que genere alertas para reservas con fecha de vencimiento cercana.

- **Optimización del rendimiento en listados**
  - Problema: Carga lenta en listados con gran cantidad de productos o pedidos.
  - Causa probable: Consultas sin optimizar.
  - Recomendación: Aplicar `select_related`, `prefetch_related` e índices adicionales en campos críticos.

Estas recomendaciones permitirán mejorar la robustez del sistema, prevenir errores operativos y optimizar la experiencia tanto para usuarios clientes como administradores.

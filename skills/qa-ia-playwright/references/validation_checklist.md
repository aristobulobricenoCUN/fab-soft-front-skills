# Checklist de 28 categorías de validación

Genera CP de cada categoría solo si el elemento correspondiente existe en el módulo (no inventes elementos).

## Funcionales
1. Camino feliz por cada flujo/formulario.
2. Flujos alternos: campos obligatorios vacíos, formatos inválidos, valores límite, caracteres especiales/HTML básico, doble clic/doble submit, cancelar a mitad de flujo, atrás del navegador a mitad de proceso, recarga con formulario a medio llenar, cerrar/reabrir modal sin perder datos.

## Datos
3. Payload enviado vs. dato ingresado por el usuario (comparación campo a campo vía Network).
4. Respuesta del backend vs. lo renderizado en UI.
5. IDs/referencias correctas (no mostrar datos de otro registro).
6. Duplicados/registros fantasma por doble submit.
19. Campos vacíos/null/undefined en UI: por cada columna visible, verificar que si el response trae el dato, se muestre; diferenciar vacío legítimo (placeholder controlado tipo "—") de vacío por bug de binding.
20. Congruencia del dato en todo el recorrido: usar un valor de referencia único (ej. `QA-TEST-<timestamp>`) y verificar que se mantenga exacto (sin truncar, sin perder acentos/caracteres especiales) en: confirmación inmediata, pantallas intermedias, vista de detalle posterior, listados, documento descargado si aplica.

## Errores
7. Congruencia mensaje de error vs. status code real del Network (ej. archivo excede tamaño máximo → 413/400, nunca 404 ni 500; ningún error técnico crudo/stack trace debe filtrarse a la UI).
8. Manejo de expiración de sesión y acceso sin permisos.
9. Notificaciones/toasts congruentes con el resultado real de la acción.

## Contenido/UX
10. Ortografía y gramática de todo texto visible.
11. Textos placeholder de desarrollo olvidados ("Lorem ipsum", "test123", "TODO").
12. Consistencia de terminología entre pantallas.
13. Responsive: mismo caso en 375px (móvil) y 1440px (desktop).
14. Accesibilidad básica: labels asociados a campos, contraste mínimo, orden de tabulación, alt en imágenes.
23. Límite de caracteres — claridad de UX: identificar cuál alternativa implementó el dev (no deja escribir más / bloquea el botón / muestra mensaje) y validar que sea clara (contador visible, tooltip, mensaje en tiempo real). Probar pegar texto (Ctrl+V) que exceda el límite de una sola vez.

## Multimedia / archivos
13b. Descargas: el archivo se genera, extensión correcta, no corrupto/vacío, contenido = lo mostrado en pantalla, nombre coherente, comportamiento ante fallo del servidor durante generación.
25. Carga de archivos: tipos permitidos vs. rechazados, extensión falsa, archivo corrupto, límite exacto de tamaño, mensaje de error congruente con status code real.
14b. Gráficas: renderiza, datos coinciden con backend y con la tabla relacionada, se actualiza con filtros, tooltips correctos, comportamiento con datos vacíos o valores extremos.

## Interacción
15. Botones: estado habilitado/deshabilitado correcto, estado de carga visible, sin acciones huérfanas, ocultos/deshabilitados según permisos.
16. Tablas/filtros/búsqueda/paginación: filtros combinados coherentes, búsqueda sin resultados con mensaje claro, paginación mantiene filtros, ordenamiento correcto, "limpiar filtros" sin dejar filtros fantasma en backend.
17. Formatos regionales: fechas, moneda, zona horaria consistentes.

## IA embebida (solo si el módulo tiene esta característica)
22. Congruencia de la respuesta de IA con lo diligenciado: comparar input exacto vs. salida de la IA; verificar que la salida reaccione si se cambia un campo determinante; verificar estabilidad ante el mismo input repetido; verificar manejo de timeout/error del servicio de IA; verificar que la IA no invente datos (alucinación) ni exponga información sensible de más.
24. Inputs redundantes o poco lógicos para IA: texto repetido/redundante, contradicciones internas en el formulario, texto sin relación al contexto esperado, intento ligero de instrucción al modelo dentro del campo (si la IA la obedece, es hallazgo crítico y se escala a seguridad sin profundizar), comportamiento ante campos vacíos que la IA debe analizar.

## Casos técnicos avanzados
26. Concurrencia: mismo registro editado desde dos pestañas/sesiones simultáneas.
28. Pérdida de conexión a mitad de un submit (interceptar y abortar el request): debe informar claramente sin perder los datos ya ingresados.

## Criterio de prioridad de bugs
- **Alta**: pérdida/corrupción de datos, error 500 expuesto al usuario, bloqueo de flujo crítico, datos de un registro mostrados en otro, IA obedeciendo instrucciones inyectadas.
- **Media**: mensaje de error incongruente con status code, campo null/vacío por bug de binding, descarga con contenido distinto al mostrado, gráfica desincronizada, respuesta de IA incongruente con el input.
- **Baja**: ortografía, formato de fecha/moneda inconsistente, placeholders olvidados, UX de límite de caracteres sin señal clara, detalles visuales menores.

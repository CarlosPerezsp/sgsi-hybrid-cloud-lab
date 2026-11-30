# Evidencias públicas del ensayo del 26/11/2026

| Pieza | Qué demuestra | Límite |
|---|---|---|
| [Portal inicial](01-portal-inicial.svg) | Tres registros ficticios visibles | No prueba procedencia del respaldo |
| [Generación del respaldo](02-respaldo-generacion.svg) | Versión del objeto seleccionado en GCP | Metadatos visibles, no una restauración |
| [Portal recuperado](04-portal-recuperado.svg) | Aplicación funcional con los mismos valores | Tomada después del cierre del cronómetro |
| [Conexión real](app-connection.json) | Base nueva, usuario lector, permisos y filas | Resultado histórico, no consulta en vivo |
| [Métricas](results.json) y [comparaciones](comparisons.json) | Tiempo, cota temporal y preservación del original | El snapshot exacto no se registró |

Los JPEG originales se publican dentro de contenedores SVG para visualizarlos en GitHub; sus bytes se conservan sin modificación, recorte ni redimensionamiento. Se excluyeron la captura de caída con hostname de sesión y la captura de terminal con cuenta personal. El incidente y la secuencia completa se describen en el [acta pública](../docs/test-results.md); el paquete privado conserva los originales.

Los JSON `results.json` y `app-connection.json` son copias byte a byte de los archivos del ensayo. `comparisons.json` es un resumen calculado a partir de los archivos preservados, no una captura de terminal ni una nueva ejecución contra la infraestructura.

El dump no se publica. Los valores de ejemplo son ficticios y están en [data](../data/calificaciones.csv).

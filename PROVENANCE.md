# Procedencia de esta versión pública

Fuentes: acta SIM-01 del 26/11/2026, paquete de evidencia preservado y código de automatización del 24/11/2026. La ubicación Windows indicada por Carlos no pudo leerse con el navegador; esta versión utiliza las copias verificadas ya disponibles. No incluye archivos adicionales de esa carpeta que no se hayan revisado.

| Material | Tratamiento |
|---|---|
| Cliente Python | Bucket e identidad esperada parametrizados; validación de configuración añadida |
| Exportador | Ruta personal reemplazada por `/srv/sgsi-portal` |
| Unidades systemd | Copiadas de la implementación de laboratorio |
| Configuración | Ejemplos con placeholders; claves/endpoints reales excluidos |
| Capturas seleccionadas | JPEG originales embebidos en SVG; bytes/píxeles sin edición y hashes conservados |
| Métricas y conexión | JSON originales sin modificación |
| Comparaciones | Resumen nuevo calculado desde archivos de evidencia originales |
| Documentación | Redacción pública nueva basada en el acta y las verificaciones registradas |

Las modificaciones de publicación no se desplegaron en GCP. Las pruebas locales del repositorio y la prueba híbrida histórica tienen alcances distintos. No se publican dumps, claves, logs completos, guías de evaluación ni documentos académicos con datos personales.

Los hashes de procedencia están en [provenance.json](evidence/provenance.json). La integridad del contenido público se comprueba con `sha256sum -c evidence/SHA256SUMS.txt` desde la raíz.

No se incluye un video porque no se dispone de una grabación revisada para publicación. No se acredita una segunda simulación completada ni un gasto final no consultado.

# Validación de la versión pública

Fecha: 30/11/2026. Plataforma: Linux con Python 3.12.14.

- `python3 -m unittest discover -s tests -v`: **7 pruebas correctas**.
- `python3 -m py_compile scripts/sgsi-backup-diario.py`: correcto.
- `sh -n scripts/sgsi-export-academico.sh`: correcto.
- Referencias Markdown locales y patrones de datos sensibles revisados antes de subir.
- Tres contenedores SVG verificados contra los bytes JPEG originales mediante SHA-256.

Las pruebas locales simulan las respuestas de SSH y Cloud Storage. Comprueban placeholders rechazados, carga de identidad esperada, precondición de no sobrescritura, rechazo de checksum distinto, manejo de HTTP 412, rechazo de un dump inválido y que una carga parcial no actualice `last-success.json`. No despliegan infraestructura ni generan un nuevo ensayo cloud.

La evidencia del flujo híbrido real se conserva por separado en el [resultado histórico](test-results.md).

# Reproducción y validación

## Validación local del código público

Requisitos: Linux y Python 3.9 o superior. El cliente usa `resource` y `fcntl`; no es un programa nativo de Windows. Las pruebas emplean mocks y no requieren librerías externas.

```bash
git clone https://github.com/CarlosPerezsp/sgsi-hybrid-cloud-lab.git
cd sgsi-hybrid-cloud-lab
python3 -m unittest discover -s tests -v
python3 -m py_compile scripts/sgsi-backup-diario.py
sh -n scripts/sgsi-export-academico.sh
```

Los datos de `data/calificaciones.csv` son ficticios y corresponden a los valores del ejercicio histórico. Se incluye un SQL de referencia para un entorno desechable preparado por el operador, no un dump de la base original.

## Adaptación al entorno híbrido

1. Crear o reutilizar un proyecto, VPC y subred propios. Verificar costo y permisos antes de desplegar.
2. Preparar VM, pfSense y Ubuntu con WireGuard y reglas limitadas a los extremos autorizados.
3. Generar claves localmente, confirmar las claves públicas de host por un canal independiente y conservar StrictHostKeyChecking.
4. Crear un bucket privado y una cuenta de carga con Object Creator en ese bucket. No dar permisos de administrador por comodidad.
5. Habilitar el exportador restringido en Ubuntu con una política SSH/sudo revisada por su administrador. El wrapper por sí solo no impone todas las restricciones de la cuenta.
6. Copiar `config/examples/backup-config.json.example` a `/etc/sgsi-backup/config.json` y reemplazar bucket, identidad y fecha de fin. Las direcciones privadas del ejemplo deben adaptarse si cambia la topología.
7. Instalar el programa como `/usr/local/sbin/sgsi-backup-diario`, crear el usuario de sistema y directorios protegidos y revisar las unidades systemd antes de habilitarlas.
8. Revisar la ruta de proyecto del exportador `/srv/sgsi-portal/compose.yaml`; sustituye la ruta personal de la implementación histórica.
9. El preflight comprueba archivos e identidad. Ejecutar una exportación manual, descargarla y restaurarla antes de confiar en el timer.

`lab_end_date` limita la ejecución. El ejemplo conserva la fecha objetivo original del laboratorio; una reproducción posterior debe revisarla explícitamente. Ninguna prueba local modifica esa fecha ni habilita servicios.

La versión pública parametriza bucket e identidad en el JSON. Estas modificaciones se validan con pruebas locales; la evidencia real de GCP corresponde a la versión original, no a un despliegue de la adaptación.

## Qué se necesita para repetir la recuperación completa

- Aplicación de prueba aislada conectable a la nueva base, PostgreSQL y herramientas compatibles con su dump.
- Acceso humano autorizado para descarga y administración, separado del exportador.
- Copia reciente, generaciones registradas, claves locales, túneles y mecanismo de visualización preparados.
- El procedimiento de [respaldo y restauración](backup-restore.md) y un nuevo identificador de ensayo.

Este repositorio documenta el flujo y aporta el cliente de respaldo. La app completa, los secretos y el aprovisionamiento automático integral quedan fuera de esta versión.

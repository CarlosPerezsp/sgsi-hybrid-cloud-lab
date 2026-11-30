# Procedimiento de respaldo y recuperación

## Respaldo del laboratorio

La VM usa una clave SSH dedicada y host verificado para solicitar un dump CUSTOM al exportador de Ubuntu. El exportador ejecuta `pg_dump -Fc` dentro del contenedor `db`. La VM calcula SHA-256 y carga dump, checksum y manifiesto en Cloud Storage con su identidad adjunta.

Cada nombre incluye UTC y un identificador único. `ifGenerationMatch=0` evita reemplazar un objeto vivo. El manifiesto COMPLETE se carga al final; una carga parcial no se considera un respaldo completo. Un error conserva los archivos locales y registra BACKUP_FAILED.

Los tokens temporales se utilizan en memoria. El servicio tiene un usuario Linux dedicado, UMask=0077, directorio de estado protegido, validación de host SSH y bloqueo para evitar dos exportaciones simultáneas. El límite de 64 MiB del dump es una decisión del laboratorio.

## Antes de un nuevo ensayo

- Confirmar máquinas encendidas, relojes, VPN, SSH y HTTP 200.
- Preparar un respaldo reciente y comprobar el estado COMPLETE y su fecha real. `last-success.json` puede ser antiguo tras un fallo.
- Crear un identificador único y una base destino que no exista.
- Conservar el CSV completo ordenado, estado de servicios e integridad del código original.
- Tener listo el portal aislado y el procedimiento para conectarlo a la base recuperada.
- Revisar privilegios de la cuenta humana de descarga y del administrador de restauración.

## Secuencia manual

1. Registrar T0 UTC y reloj monotónico del coordinador; detener únicamente la aplicación de prueba.
2. Verificar indisponibilidad del servicio de prueba y salud del original.
3. Descargar dump, checksum y manifiesto **después de T0**, fijados por generación.
4. Verificar hash en el coordinador y de nuevo al transferir a Ubuntu.
5. Crear una base independiente y restaurar con herramientas compatibles.
6. Otorgar solo lectura al usuario de la aplicación en esa base.
7. Levantar el portal de prueba, comprobar HTTP 200, base/usuario efectivos y todas las filas.
8. Comparar el original antes/después y registrar Tfin tras aceptar la recuperación.

## Comandos de referencia

Son instrucciones para un operador autorizado y un entorno preparado. No se ejecutan desde este documento. Sustituir todas las variables y no usar `academico` como base de recuperación.

```bash
# En el coordinador, dentro de una carpeta nueva:
gcloud storage cp "$DUMP_URI#$DUMP_GEN" "$DUMP_NAME"
gcloud storage cp "$HASH_URI#$HASH_GEN" "$DUMP_NAME.sha256"
gcloud storage cp "$MANIFEST_URI#$MANIFEST_GEN" manifest.json
sha256sum --check "$DUMP_NAME.sha256"
```

Tras transferir por el canal autorizado a Ubuntu:

```bash
sha256sum --check "$DUMP_NAME.sha256"
docker compose -f "$PG_COMPOSE" exec -T db \
  createdb -U postgres -T template0 "$RECOVERY_DB"
docker compose -f "$PG_COMPOSE" exec -T db \
  pg_restore --exit-on-error --no-owner --no-privileges \
  -U postgres -d "$RECOVERY_DB" < "$DUMP_NAME"
```

La administración local del ensayo utilizó `sudo docker`; los comandos anteriores omiten `sudo` para permitir adaptarlos al modelo de acceso autorizado. No agregar un usuario al grupo Docker como forma de eludir restricciones.

Si un hash no coincide, el destino existe o falla `pg_restore`, detener el intento y conservar su salida. No usar `--clean`, `DROP DATABASE` ni eliminar volúmenes del original. El reinicio del portal desde su base inicial es una recuperación alternativa del servicio y debe registrarse como tal.

## Criterios de aceptación

HTTP 200 es necesario, pero no suficiente. Comprobar identidad real de la conexión, permisos, comparación completa de datos, integridad del original, procedencia del objeto y marcas temporales. Si cambia el coordinador, no mezclar relojes monotónicos de equipos distintos.

El timer diario requiere disponibilidad del host local, pfSense, Ubuntu, PostgreSQL y VM cloud. No enciende máquinas apagadas ni acredita éxito de la ejecución anterior.

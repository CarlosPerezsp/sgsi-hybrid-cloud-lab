# Lecciones aprendidas

## Una VPN activa no demuestra que la aplicación esté disponible

En la preparación del 27/11 se comprobó WireGuard activo, handshake reciente, ruta por wg0 y SSH a Ubuntu. Aun así, HTTP fallaba: los contenedores habían quedado detenidos tras el reinicio de Ubuntu.

Se verificaron por separado red, SSH, listeners, Docker y salud de la aplicación. Se iniciaron los contenedores existentes y se reconstruyó la visualización por túneles. El portal original y el de prueba volvieron a HTTP 200. Esto fue preparación, no una nueva medición de recuperación desde GCP.

**Mejora:** verificar políticas de reinicio y arranque de Docker/Compose, dependencias y salud después de un reinicio; no abrir más firewall para resolver una aplicación detenida.

## Un temporizador habilitado no equivale a una copia disponible

La programación diaria se configuró, pero los disparos del 25/26 registraron errores SSH. Las ejecuciones manuales exitosas no convierten esos intentos fallidos en éxito.

**Mejora:** alertar por fallos y por antigüedad del último manifiesto completo, y probar con los equipos locales disponibles en el horario real.

## HTTP 200 no identifica la base recuperada

El portal podría estar leyendo la base anterior. Se comprobó la base y el usuario efectivos de la ruta de aplicación, además de las filas y sus permisos.

## Integridad y procedencia requieren controles distintos

La generación fija la versión del objeto; SHA-256 comprueba los bytes. Ninguno prueba por sí solo la restauración funcional. La aceptación incluyó carga, descarga posterior a T0, integridad, restauración y validación de aplicación.

## Medir el flujo completo evita conclusiones incorrectas

El primer ensayo duró 30 min 13,892 s incluyendo pausas, no solo `pg_restore`. La cota de RPO usa el inicio del respaldo. Se preservaron los límites del alcance y la separación entre metas, observaciones y garantías.

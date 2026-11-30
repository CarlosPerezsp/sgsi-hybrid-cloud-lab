# Controles y estado de evidencia

Este inventario describe lo que respaldan las pruebas conservadas; no certifica el estado en vivo del proyecto.

| Control | Implementación / evidencia |
|---|---|
| Acceso humano a VM | IAP, OS Login y MFA utilizados durante las sesiones administrativas |
| Firewall cloud | SSH desde IAP; WireGuard desde el origen de pfSense /32 |
| VPN | Handshake, tráfico, rutas y pings bidireccionales comprobados |
| Bucket privado | Standard, regional, acceso uniforme y prevención de acceso público configurados |
| Cuenta de carga | Storage Object Creator limitado al bucket según la configuración del laboratorio |
| Exportador Ubuntu | Usuario dedicado, sin contraseña ni grupo Docker; comando forzado y SSH limitado al origen VPN |
| Administración Ubuntu | Cuenta separada con sudo docker para el ensayo; es acceso privilegiado de laboratorio |
| Validación de host SSH | Clave de host fijada y StrictHostKeyChecking=yes |
| Autenticación de carga | Cuenta de servicio adjunta y token temporal en memoria; sin clave JSON exportada |
| Integridad | Hash en ambos destinos, tamaño, generación y manifiesto COMPLETE |
| Aplicación recuperada | Usuario lector; SELECT permitido y escritura de calificaciones deshabilitada |
| Registro local | journald y recibos de ejecución |
| Ejecución diaria continua | No acreditada: se documentaron fallos nocturnos de SSH |
| Centralización de logs y alertas | Integración completa no acreditada en esta evidencia |

Object Creator permite crear objetos; no atribuirle lectura o eliminación. La descarga del ejercicio se realizó con una identidad humana autorizada. El acceso uniforme elimina el uso de ACL de objetos y centraliza el control en IAM; la prevención de acceso público no sustituye revisar las identidades autorizadas.

## Datos publicados

- Datos de notas ficticios, medidas históricas y capturas revisadas.
- Ejemplos de configuración con placeholders para bucket, proyecto, claves y endpoints públicos.
- Sin claves privadas/públicas operativas, contraseñas, tokens, archivos .env reales ni respaldos binarios.
- Los registros completos se conservan fuera de este repositorio. La captura de terminal con cuenta personal y la captura con hostname de sesión se excluyen de la versión pública.

La revisión del contenido y de su historial debe preceder a la publicación. `.gitignore` complementa esa revisión; no elimina archivos ya versionados.

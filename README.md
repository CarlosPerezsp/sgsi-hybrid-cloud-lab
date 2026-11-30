# Hybrid Cloud Security Lab

**Seguridad híbrida y recuperación verificable de PostgreSQL con Google Cloud, pfSense y WireGuard.**

Proyecto académico aplicado de Carlos Pérez, con apoyo de Yancor en el entorno local. Combina administración Linux, redes, IAM, almacenamiento privado y continuidad. El caso documentado es una recuperación manual de una instancia de prueba del portal académico, con datos ficticios.

> **English overview.** A hands-on hybrid security lab connecting Google Cloud to an on-premises PostgreSQL environment through WireGuard. It documents least-privilege access, external backups, checksum verification and a controlled recovery exercise. Historical results are separated from reusable examples and outstanding operational improvements.

## Resultado demostrado

| Comprobación del 26/11/2026 | Resultado |
|---|---|
| Recuperación funcional | HTTP 200 y tres registros completos |
| Integridad | SHA-256 verificado en Cloud Shell y Ubuntu |
| Aislamiento | Restauración en una base nueva; original conservado |
| Identidad de aplicación | `sim01_lector`, lectura permitida y escritura deshabilitada |
| Duración integral observada | **30 min 13,892 s**, incluyendo pausas manuales |
| Antigüedad conservadora del respaldo | **9 min 33,512 s** |

Las metas del proceso de consulta de notas eran RTO de 8 horas y RPO de 4 horas. Las mediciones quedaron dentro de esas metas **para este ensayo aislado**. El instante exacto del snapshot no se registró: el inicio del respaldo se usa como cota conservadora. Una copia diaria no garantiza un RPO continuo de cuatro horas.

![Portal recuperado con datos ficticios](evidence/04-portal-recuperado.svg)

## Arquitectura

```mermaid
flowchart TB
  A[Administrador] -->|IAP, OS Login y MFA| V[VM Google Cloud]
  V <-->|WireGuard UDP 51820| P[pfSense]
  P -->|Reglas limitadas| U[Ubuntu con Docker]
  U --> D[PostgreSQL y portal]
  V -->|SSH restringido para exportar| U
  V -->|Identidad adjunta y objetos nuevos| B[Cloud Storage privado]
```

La visualización del portal de prueba utiliza túneles SSH y Web Preview; el servicio escucha en loopback. Las conexiones de administración y exportación usan identidades y restricciones distintas.

## Tecnologías y decisiones

- **Google Cloud:** VPC personalizada, Compute Engine, Cloud Storage e IAM.
- **Acceso administrativo:** IAP, OS Login y MFA; SSH restringido al rango de IAP.
- **Conectividad híbrida:** WireGuard con rutas de host y reglas de pfSense limitadas.
- **Datos y aplicación:** Ubuntu, Docker Compose y PostgreSQL; portal lector con datos ficticios.
- **Respaldo:** Python estándar, SSH restringido, dump CUSTOM, SHA-256, generaciones y manifiesto final.
- **Operación:** unidades systemd y registros en journald.

## Explorar el trabajo

| Documento | Contenido |
|---|---|
| [Arquitectura](docs/architecture.md) | Componentes, direcciones de laboratorio y puertos |
| [Controles de seguridad](docs/security-controls.md) | IAM, MFA, IAP, VPN y separación de identidades |
| [Respaldo y restauración](docs/backup-restore.md) | Preparación y procedimiento manual seguro |
| [Resultados del ensayo](docs/test-results.md) | Línea de tiempo, criterios y límites |
| [Lecciones aprendidas](docs/lessons-learned.md) | Incidentes y diagnóstico |
| [Reproducción](docs/reproduction.md) | Validación local y requisitos del entorno híbrido |
| [Costos y cierre](docs/costs-and-shutdown.md) | Presupuesto y conservación de evidencias |
| [Índice de evidencias](evidence/README.md) | Capturas originales y resultados estructurados |
| [Procedencia y adaptación](PROVENANCE.md) | Qué es histórico y qué se modificó para publicación |

## Código y validación local

```bash
python3 -m unittest discover -s tests -v
python3 -m py_compile scripts/sgsi-backup-diario.py
sh -n scripts/sgsi-export-academico.sh
```

Estas comprobaciones usan la biblioteca estándar de Python y mocks: no necesitan credenciales ni acceden a GCP, SSH o PostgreSQL. La prueba real híbrida corresponde al acta histórica; no se presenta como una ejecución nueva desde este repositorio.

La versión pública del programa parametriza el bucket y la identidad esperada en una configuración. No está instalada en el laboratorio original. Los archivos de `config/examples/` contienen valores que cada operador debe adaptar. El código del portal completo y el despliegue integral no forman parte de esta versión.

Ver el [registro de validación local](docs/validation.md).

## Alcance y mejoras operativas

El respaldo completo iniciado manualmente y la restauración están documentados. Las unidades diarias se configuraron, pero el historial del 25/26 mostró fallos de SSH; esta versión no acredita funcionamiento nocturno continuo. El envío centralizado de eventos, las alertas y el reporte final de gasto requieren evidencia adicional. Consulta los [estados de controles](docs/security-controls.md).

Este proyecto no constituye una certificación ISO, un servicio productivo ni una implementación completa de un SGSI. El laboratorio puede desmontarse conservando este caso, sus fuentes y la evidencia pública.

## Autoría

- **Carlos Pérez:** configuración cloud, coordinación, operación de pruebas y documentación del portafolio.
- **Yancor:** entorno local, pfSense/Ubuntu, servicios y habilitación de accesos locales.

La versión pública conserva la fecha real de las pruebas y reconoce la colaboración. Se excluyen credenciales, claves SSH, dumps y documentos académicos con datos personales.

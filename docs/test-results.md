# SIM-01: recuperación manual verificada

**Fecha: 26/11/2026.** Operador: Carlos; apoyo local: Yancor. Ensayo `sim01_20261126_193906`.

## Línea de tiempo

| Hito | UTC | Guatemala |
|---|---|---|
| Inicio del respaldo usado como cota | 19:39:11,504183 | 13:39:11,504183 |
| T0 del incidente | 19:48:45,016325 | 13:48:45,016325 |
| Recuperación aceptada | 20:18:58,908362 | 14:18:58,908362 |

- Duración integral observada: **1813,892 s** (30 min 13,892 s).
- Cota conservadora del RPO: **573,512 s** (9 min 33,512 s).
- Metas del proceso de consulta de notas: RTO 8 h y RPO 4 h.
- Objeto: `academico_20261126T193911Z-fe9112fb.dump`, 2157 bytes.
- Generación: `1795721954120296`.
- SHA-256 del dump: `68625753ee2efb4ba818fd6b89a7ec192a6067df6c9fc3a241cbed5d1d0d317b`.

## Prueba real

1. Se conservó el estado inicial del original y el portal aislado.
2. Se detuvo solo `portal_sim01`; la vista previa dejó de funcionar.
3. Después de T0 se descargaron las generaciones seleccionadas de GCP.
4. SHA-256 coincidió en Cloud Shell y Ubuntu.
5. Se restauró en `sim01_20261126_193906_rec`, sin reemplazar `academico`.
6. La aplicación utilizó la base recuperada con `sim01_lector`: HTTP 200, lectura permitida y escritura deshabilitada.
7. El CSV ordenado original antes, recuperado y original después coincidió por completo. También coincidieron IDs de contenedores y hash de código del original antes/después.

| Estudiante ficticio | Curso | Nota |
|---|---|---:|
| DEMO-001 | Redes | 91 |
| DEMO-002 | Bases de datos | 86 |
| DEMO-003 | Seguridad | 94 |

## Interpretación

El incidente fue la indisponibilidad deliberada del portal de prueba. No se destruyó la base original ni se simuló una pérdida total del centro de datos. Restaurar en una base nueva demostró la utilidad de la copia externa de forma aislada.

El tiempo incluye pausas humanas, capturas y coordinación; no es un benchmark de `pg_restore`. La cota de RPO parte del inicio del respaldo, porque no se conservó el instante exacto del snapshot. El resultado corresponde a este ensayo y proceso; no garantiza RPO continuo de cuatro horas con copias diarias ni valida los demás procesos del BIA.

La preparación de otra repetición el 27/11 no se presenta como una segunda recuperación completada. Los JSON publicados conservan los resultados del 26/11.

Ver [evidencias](../evidence/README.md), [datos estructurados](../evidence/results.json) y [procedencia](../PROVENANCE.md).

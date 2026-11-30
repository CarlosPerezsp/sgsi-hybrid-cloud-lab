# Arquitectura y conectividad

El escenario conecta GCP con un entorno local. Las direcciones privadas son las del diseño de laboratorio; los endpoints públicos se reemplazan en los ejemplos.

| Elemento | Configuración histórica |
|---|---|
| VM cloud | Debian 12, e2-micro, us-central1-a, disco pd-standard de 10 GB |
| VPC / subred | Personalizada, 10.10.0.0/24 en us-central1 |
| IPv4 privada de VM | 10.10.0.10 |
| WireGuard VM / pfSense | 10.99.0.2/30 y 10.99.0.1/30 |
| Ubuntu | 192.168.50.10 |
| AllowedIPs del peer pfSense en VM | 10.99.0.1/32 y 192.168.50.10/32 |
| Bucket | Regional us-central1, Standard, acceso uniforme y prevención de acceso público |

## Tres recorridos distintos

1. **Administración:** operador → IAP → SSH/OS Login/MFA → VM. El administrador usa una cuenta Ubuntu separada cuando necesita operar Docker.
2. **Respaldo:** VM → SSH con origen 10.99.0.2 por WireGuard → exportador restringido de Ubuntu → dump → Cloud Storage con identidad de la VM.
3. **Visualización:** navegador autenticado → Web Preview 8082 en Cloud Shell → túnel IAP hacia VM loopback 18082 → túnel SSH por WireGuard → Ubuntu loopback 8082.

Web Preview es una herramienta de demostración; no es el alojamiento público del portal. El localhost de Ubuntu no es el localhost de Windows.

## Reglas y servicios

| Tráfico | Restricción |
|---|---|
| SSH de VM TCP 22 | Origen 35.235.240.0/20 de IAP, etiqueta específica de instancia |
| WireGuard UDP 51820 | Origen público /32 de pfSense, etiqueta específica de instancia |
| SSH de Ubuntu TCP 22 | Solo 10.99.0.2 mediante reglas locales y clave autorizada |
| Portal original TCP 8080 | Servicio local del escenario, sujeto a reglas de pfSense |
| Portal de prueba TCP 8082 | Publicación en 127.0.0.1 de Ubuntu y túneles autorizados |
| PostgreSQL TCP 5432 | Comunicación privada de contenedores; no se abre a Internet |

Las IPv4 públicas son efímeras. Un cambio exige verificar endpoint y origen permitido; no sustituir /32 por 0.0.0.0/0 para resolverlo. El alcance `cloud-platform` de la VM no concede por sí solo permisos: IAM sigue controlando las operaciones.

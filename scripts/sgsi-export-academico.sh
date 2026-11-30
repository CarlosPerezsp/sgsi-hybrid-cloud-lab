#!/bin/sh
set -eu
umask 077
if [ "$#" -ne 0 ]; then
    printf '%s\n' 'Este exportador no acepta argumentos.' >&2
    exit 64
fi
cd /srv/sgsi-portal
exec /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root /usr/bin/docker compose --project-directory /srv/sgsi-portal --file /srv/sgsi-portal/compose.yaml exec -T db pg_dump -Fc -w -U postgres -d academico

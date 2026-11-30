#!/usr/bin/env python3
"""Export PostgreSQL over restricted SSH and upload with the VM identity."""
import argparse
import base64
import datetime as dt
import fcntl
import hashlib
import json
import ipaddress
import re
import os
from pathlib import Path
import resource
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from zoneinfo import ZoneInfo

CONFIG = Path('/etc/sgsi-backup/config.json')
STATE = Path('/var/lib/sgsi-backup')
MAX_DUMP = 64 * 1024 * 1024
EXPECTED_SA = None  # Loaded from validated configuration in main().
BUCKET = None  # Loaded from validated configuration in main().
META = 'http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/'


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def emit(event, **fields):
    print(json.dumps({'timestamp': now(), 'event': event, **fields}), flush=True)


def write_json(path, data):
    tmp = path.with_suffix(path.suffix + '.tmp')
    with tmp.open('w') as f:
        json.dump(data, f, indent=2)
        f.write('\n')
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def metadata(field):
    req = urllib.request.Request(META + field, headers={'Metadata-Flavor': 'Google'})
    # The token is used in memory only and is never printed or persisted.
    with urllib.request.urlopen(req, timeout=10) as response:
        return response.read().decode().strip()


def verify_identity():
    identity = metadata('email')
    if identity != EXPECTED_SA:
        raise RuntimeError('La identidad adjunta no coincide con sgsi-respaldos')
    return identity


def upload(path, name, content_type):
    data = path.read_bytes()
    md5 = base64.b64encode(hashlib.md5(data).digest()).decode()
    query = urllib.parse.urlencode({'uploadType': 'media', 'name': name,
                                    'ifGenerationMatch': '0'})
    url = f'https://storage.googleapis.com/upload/storage/v1/b/{BUCKET}/o?{query}'
    for attempt in range(3):
        token = json.loads(metadata('token'))['access_token']
        req = urllib.request.Request(url, data=data, method='POST', headers={
            'Authorization': 'Bearer ' + token,
            'Content-Type': content_type,
            'Content-MD5': md5,
        })
        try:
            with urllib.request.urlopen(req, timeout=90) as response:
                obj = json.load(response)
        except urllib.error.HTTPError as error:
            # 412 is not treated as success: Creator cannot independently read it.
            if error.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f'Cloud Storage HTTP {error.code}; conservar archivos locales') from None
        except (urllib.error.URLError, TimeoutError, socket.timeout):
            if attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError('No se confirmo la carga; conservar archivos locales') from None
        if (obj.get('bucket') != BUCKET or obj.get('name') != name
                or int(obj.get('size', -1)) != len(data)
                or obj.get('md5Hash') != md5 or not obj.get('generation')):
            raise RuntimeError('Metadatos o checksum de la carga no coinciden')
        return {'uri': f'gs://{BUCKET}/{name}', 'generation': str(obj['generation']),
                'bytes': len(data), 'md5': md5,
                'sha256': hashlib.sha256(data).hexdigest()}
    raise RuntimeError('Carga sin confirmacion')


def config():
    value = json.loads(CONFIG.read_text())
    for field in ('source_host', 'source_address'):
        ipaddress.IPv4Address(value[field])
    if value.get('source_user') != 'sgsi-backup-export':
        raise RuntimeError('Utilizar el exportador dedicado sgsi-backup-export')
    bucket = value.get('bucket', '')
    identity = value.get('service_account', '')
    if ('REPLACE' in bucket or not re.fullmatch(r'[a-z0-9][a-z0-9._-]{1,220}[a-z0-9]', bucket)):
        raise RuntimeError('Configurar el nombre real del bucket propio')
    if ('REPLACE' in identity or not re.fullmatch(r'[a-z][a-z0-9-]*@[a-z0-9-]+\.iam\.gserviceaccount\.com', identity)):
        raise RuntimeError('Configurar la identidad adjunta esperada')
    dt.date.fromisoformat(value['lab_end_date'])
    return value


def ssh_command(cfg):
    key = STATE / 'id_ed25519'
    hosts = Path('/etc/sgsi-backup/known_hosts')
    if not key.is_file() or not hosts.is_file() or hosts.stat().st_size == 0:
        raise RuntimeError('Falta la clave exclusiva o la clave de host confirmada por el administrador local')
    if key.stat().st_mode & 0o077:
        raise RuntimeError('La clave SSH privada debe tener permisos 600')
    return ['/usr/bin/ssh', '-F', '/dev/null', '-T', '-b', cfg['source_address'],
            '-i', str(key), '-o', 'BatchMode=yes', '-o', 'IdentitiesOnly=yes',
            '-o', 'StrictHostKeyChecking=yes', '-o', 'UserKnownHostsFile=' + str(hosts),
            '-o', 'GlobalKnownHostsFile=/dev/null', '-o', 'PasswordAuthentication=no',
            '-o', 'KbdInteractiveAuthentication=no', '-o', 'ConnectTimeout=10',
            '-o', 'ServerAliveInterval=15', '-o', 'ServerAliveCountMax=2',
            cfg['source_user'] + '@' + cfg['source_host'], 'sgsi-export-academico']


def export_dump(cfg, path):
    command = ssh_command(cfg)
    def limit_output():
        resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_DUMP, MAX_DUMP))
    with path.open('xb') as output:
        try:
            result = subprocess.run(command, stdout=output, stderr=subprocess.PIPE,
                                    timeout=240, preexec_fn=limit_output)
        except subprocess.TimeoutExpired:
            raise RuntimeError('La exportacion SSH supero 240 segundos') from None
    if result.returncode != 0:
        # Keep the actual error in a protected file; no credentials are arguments.
        path.with_suffix('.ssh-error.txt').write_bytes(result.stderr)
        raise RuntimeError(f'Exportacion SSH fallo con codigo {result.returncode}')
    with path.open('rb') as f:
        magic = f.read(5)
    if magic != b'PGDMP' or not 100 < path.stat().st_size <= MAX_DUMP:
        raise RuntimeError('La exportacion no es un dump PostgreSQL CUSTOM valido')


def probe():
    identity = verify_identity()
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:8]
    path = STATE / ('permission-probe-' + stamp + '.json')
    write_json(path, {'kind': 'permission_probe', 'identity': identity, 'timestamp': now(),
                      'note': 'Prueba de escritura; no contiene un respaldo de base de datos.'})
    receipt = upload(path, 'pruebas/permisos-cuenta-servicio/' + path.name, 'application/json')
    write_json(STATE / 'permission-probe-receipt.json', receipt)
    emit('WRITE_PROBE_OK', identity=identity, **receipt)


def backup(cfg):
    local_day = dt.datetime.now(ZoneInfo('America/Guatemala')).date()
    if local_day > dt.date.fromisoformat(cfg['lab_end_date']):
        emit('SKIPPED_AFTER_LAB_END', lab_end_date=cfg['lab_end_date'])
        return
    if shutil.disk_usage(STATE).free < 512 * 1024 * 1024 + MAX_DUMP:
        raise RuntimeError('Espacio local insuficiente; revisar antes de generar otra copia')
    identity = verify_identity()
    started = now()
    run_id = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:8]
    folder = STATE / 'runs' / run_id
    folder.mkdir(parents=True, mode=0o700)
    dump = folder / ('academico_' + run_id + '.dump')
    emit('BACKUP_STARTED', run_id=run_id, source_host=cfg['source_host'], identity=identity)
    export_dump(cfg, dump)
    sha = hashlib.sha256(dump.read_bytes()).hexdigest()
    checksum = folder / (dump.name + '.sha256')
    checksum.write_text(sha + '  ' + dump.name + '\n')
    prefix = 'respaldos/academico/diario/' + run_id + '/'
    data_receipt = upload(dump, prefix + dump.name, 'application/octet-stream')
    hash_receipt = upload(checksum, prefix + checksum.name, 'text/plain')
    manifest = {'status': 'COMPLETE', 'run_id': run_id, 'started_utc': started,
                'completed_utc': now(), 'source_host': cfg['source_host'],
                'source_database': 'academico', 'identity': identity,
                'dump': data_receipt, 'checksum': hash_receipt}
    record = folder / 'manifest.json'
    write_json(record, manifest)
    # Commit marker is written last. A partial run never emits BACKUP_OK.
    marker = upload(record, prefix + 'manifest.json', 'application/json')
    receipt = {**manifest, 'manifest': marker}
    write_json(folder / 'receipt.json', receipt)
    write_json(STATE / 'last-success.json', receipt)
    write_json(STATE / 'status.json', {'status': 'OK', 'timestamp': now(),
                                      'run_id': run_id, 'manifest': marker})
    emit('BACKUP_OK', run_id=run_id, identity=identity, sha256=sha,
         bytes=dump.stat().st_size, dump=data_receipt, manifest=marker)
    # No automatic deletion or retention lock is configured by this script.


def main():
    global BUCKET, EXPECTED_SA
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('--upload-probe', action='store_true')
    parser.add_argument('--preflight', action='store_true')
    args = parser.parse_args()
    try:
        cfg = config()
        BUCKET = cfg['bucket']
        EXPECTED_SA = cfg['service_account']
        if args.upload_probe:
            probe()
            return 0
        ssh_command(cfg)
        if args.preflight:
            emit('PREFLIGHT_OK', identity=verify_identity(),
                 note='Verifica archivos e identidad; no prueba todavia SSH ni respaldo.')
            return 0
        with (STATE / 'backup.lock').open('a') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                emit('SKIPPED_ALREADY_RUNNING')
                return 0
            backup(cfg)
        return 0
    except Exception as error:
        failure = {'status': 'ERROR', 'timestamp': now(), 'error': str(error)}
        try:
            write_json(STATE / 'status.json', failure)
        except OSError:
            pass
        emit('BACKUP_FAILED', error=str(error))
        return 1


if __name__ == '__main__':
    sys.exit(main())

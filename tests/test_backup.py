import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

MODULE = Path(__file__).resolve().parents[1] / 'scripts' / 'sgsi-backup-diario.py'
spec = importlib.util.spec_from_file_location('backup_client', MODULE)
backup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backup)

class Response:
    def __init__(self, value):
        self.value = value
    def __enter__(self):
        return self
    def __exit__(self, *args):
        pass
    def read(self):
        return json.dumps(self.value).encode()

class BackupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.cfg = {
            'source_host': '192.168.50.10', 'source_address': '10.99.0.2',
            'source_user': 'sgsi-backup-export', 'bucket': 'example-backup-bucket',
            'service_account': 'sgsi-respaldos@example-project.iam.gserviceaccount.com',
            'lab_end_date': '2026-12-05'
        }
    def tearDown(self):
        self.temp.cleanup()
    def test_template_configuration_is_rejected(self):
        p = self.root/'config.json'
        data = dict(self.cfg, bucket='REPLACE_WITH_YOUR_BUCKET')
        p.write_text(json.dumps(data))
        with patch.object(backup, 'CONFIG', p):
            with self.assertRaises(RuntimeError):
                backup.config()
    def test_main_loads_bucket_and_expected_identity_before_preflight(self):
        with patch.object(backup, 'config', return_value=self.cfg), \
             patch.object(backup, 'ssh_command'), \
             patch.object(backup, 'verify_identity', return_value=self.cfg['service_account']), \
             patch.object(backup, 'emit'), \
             patch.object(backup.sys, 'argv', ['client', '--preflight']):
            self.assertEqual(backup.main(), 0)
            self.assertEqual(backup.BUCKET, self.cfg['bucket'])
            self.assertEqual(backup.EXPECTED_SA, self.cfg['service_account'])
    def test_upload_checks_hash_and_does_not_overwrite(self):
        p = self.root/'test.dump'
        p.write_bytes(b'PGDMP' + b'x'*200)
        md5 = base64.b64encode(hashlib.md5(p.read_bytes()).digest()).decode()
        reply = {'bucket': self.cfg['bucket'], 'name':'copies/test.dump',
                 'size': str(p.stat().st_size), 'md5Hash': md5, 'generation':'123'}
        with patch.object(backup, 'BUCKET', self.cfg['bucket']), \
             patch.object(backup, 'metadata', return_value='{"access_token":"test-only"}'), \
             patch.object(backup.urllib.request, 'urlopen', return_value=Response(reply)) as call:
            receipt = backup.upload(p, 'copies/test.dump', 'application/octet-stream')
        self.assertIn('ifGenerationMatch=0', call.call_args.args[0].full_url)
        self.assertEqual(receipt['generation'], '123')
        self.assertEqual(receipt['sha256'], hashlib.sha256(p.read_bytes()).hexdigest())
    def test_upload_rejects_remote_checksum_mismatch(self):
        p = self.root/'test.dump'; p.write_bytes(b'test bytes')
        reply = {'bucket':self.cfg['bucket'],'name':'x','size':'10',
                 'md5Hash':'wrong','generation':'123'}
        with patch.object(backup, 'BUCKET', self.cfg['bucket']), \
             patch.object(backup, 'metadata', return_value='{"access_token":"test-only"}'), \
             patch.object(backup.urllib.request, 'urlopen', return_value=Response(reply)):
            with self.assertRaises(RuntimeError):
                backup.upload(p, 'x', 'application/octet-stream')
    def test_existing_object_412_is_not_treated_as_success(self):
        p = self.root/'test.dump'; p.write_bytes(b'test')
        err = urllib.error.HTTPError('https://storage.googleapis.com/',412,'exists',{},None)
        with patch.object(backup, 'BUCKET', self.cfg['bucket']), \
             patch.object(backup, 'metadata', return_value='{"access_token":"test-only"}'), \
             patch.object(backup.urllib.request, 'urlopen', side_effect=err) as call:
            with self.assertRaisesRegex(RuntimeError, '412'):
                backup.upload(p, 'x', 'application/octet-stream')
            self.assertEqual(call.call_count, 1)
    def test_export_rejects_non_custom_dump(self):
        def fake_run(command, stdout, **kwargs):
            stdout.write(b'NOT_A_POSTGRES_DUMP' * 10)
            return subprocess.CompletedProcess(command, 0, b'', b'')
        with patch.object(backup, 'ssh_command', return_value=['ssh','example']), \
             patch.object(backup.subprocess, 'run', side_effect=fake_run):
            with self.assertRaisesRegex(RuntimeError, 'CUSTOM'):
                backup.export_dump(self.cfg, self.root/'invalid.dump')
    def test_partial_upload_never_writes_last_success(self):
        folder = self.root/'runs'; folder.mkdir()
        def fake_export(cfg, path):
            path.write_bytes(b'PGDMP' + b'x'*200)
        outcomes = [{'uri':'example','generation':'1'},RuntimeError('upload failed')]
        with patch.object(backup, 'STATE', self.root), \
             patch.object(backup.shutil, 'disk_usage', return_value=type('Disk',(),{'free':10**10})()), \
             patch.object(backup, 'verify_identity', return_value=self.cfg['service_account']), \
             patch.object(backup, 'export_dump', side_effect=fake_export), \
             patch.object(backup, 'upload', side_effect=outcomes), \
             patch.object(backup, 'emit'), \
             patch.object(backup.dt, 'date') as date_mock:
            date_mock.fromisoformat.return_value = backup.dt.datetime.now().date() + backup.dt.timedelta(days=1)
            with self.assertRaisesRegex(RuntimeError, 'upload failed'):
                backup.backup(self.cfg)
        self.assertFalse((self.root/'last-success.json').exists())

if __name__ == '__main__':
    unittest.main()

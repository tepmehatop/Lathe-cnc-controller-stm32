"""Package the two local factory builds. Keep matching symbols outside the ZIP."""
from pathlib import Path
import hashlib
import os
import subprocess
import shutil
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# Always rebuild with the public Wi-Fi template before sharing.
pio = shutil.which('pio') or str(Path.home() / '.platformio/penv/bin/pio')
subprocess.run([pio, 'run', '-e', 'jc8012p4a1c_v3', '-e', 'jc8012p4a1c_v3_diag'],
               cwd=ROOT, check=True, env={**os.environ, 'PLATFORMIO_BUILD_FLAGS': '-DELS_RELEASE'})
OUT = ROOT / 'build' / 'p4-v3-test1'
OUT.mkdir(parents=True, exist_ok=True)
files = {name: (HERE / name).read_bytes() for name in ('START.txt', 'LOG.html')}
for suffix, name in [('', '1-ELS-V3'), ('_diag', '2-TEST-V3')]:
    build = ROOT / '.pio/build' / ('jc8012p4a1c_v3' + suffix)
    data = (build / 'firmware.factory.bin').read_bytes()
    for offset, part in [(0x2000, 'bootloader'), (0x8000, 'partitions'), (0x10000, 'firmware')]:
        blob = (build / (part + '.bin')).read_bytes()
        if not blob or not data.startswith(blob, offset):
            raise ValueError(f'{name}: unexpected {part} at {offset:#x}')
        if part != 'partitions':
            if blob[0] != 0xe9 or blob[12:14] != b'\x12\x00' or hashlib.sha256(blob[:-32]).digest() != blob[-32:]:
                raise ValueError(f'{name}: invalid ESP32-P4 {part}')
    if (b'ELS V3 TEST 1' in data) != bool(suffix):
        raise ValueError(f'{name}: unexpected diagnostic marker')
    files[name + '.bin'] = data
    shutil.copyfile(build / 'firmware.elf', OUT / (name + '.elf'))

archive = OUT / 'ELS-10-V3-test1.zip'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for name, content in files.items():
        z.writestr(name, content)
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None:
        raise ValueError('ZIP failed CRC check')
print(archive)
print(hashlib.sha256(archive.read_bytes()).hexdigest())

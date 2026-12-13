"""Build standalone V3 diagnostics and keep ELF symbols out of public assets."""
from pathlib import Path
import hashlib
import os
import subprocess
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# Always rebuild with the public Wi-Fi template before sharing.
pio = shutil.which('pio') or str(Path.home() / '.platformio/penv/bin/pio')
panels = {'jc8012p4a1c_v3': 27, 'jc1060p470_v3': 0, 'jc1060p470iw_v3': 27}
args = [pio, 'run']
for panel in panels:
    args.extend(['-e', panel + '_diag'])
subprocess.run(args, cwd=ROOT, check=True, env={**os.environ, 'PLATFORMIO_BUILD_FLAGS': '-DELS_RELEASE'})

OUT = ROOT / 'build' / 'diag-beta3'
assets = OUT / 'assets'
assets.mkdir(parents=True, exist_ok=True)
files = {name: (HERE / name).read_bytes() for name in ('START.txt', 'LOG.html')}
for panel, pin in panels.items():
    name = 'els-diag-' + panel
    build = ROOT / '.pio/build' / (panel + '_diag')
    data = (build / 'firmware.factory.bin').read_bytes()
    for offset, part in [(0x2000, 'bootloader'), (0x8000, 'partitions'), (0x10000, 'firmware')]:
        blob = (build / (part + '.bin')).read_bytes()
        if not blob or not data.startswith(blob, offset):
            raise ValueError(f'{name}: unexpected {part} at {offset:#x}')
        if part != 'partitions':
            if blob[0] != 0xe9 or blob[12:14] != b'\x12\x00' or hashlib.sha256(blob[:-32]).digest() != blob[-32:]:
                raise ValueError(f'{name}: invalid ESP32-P4 {part}')
    if f'ELS beta.3 DIAG {panel} GPIO{pin}]'.encode() not in data:
        raise ValueError(f'{name}: wrong panel or reset pin')
    files[name + '.bin'] = data
    shutil.copyfile(build / 'firmware.elf', OUT / (name + '.elf'))

with (assets / 'DIAG-SHA256SUMS.txt').open('w', encoding='ascii') as sums:
    for name, content in files.items():
        (assets / name).write_bytes(content)
        print(hashlib.sha256(content).hexdigest(), name, sep='  ', file=sums)
print(assets)

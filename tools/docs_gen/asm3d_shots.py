#!/usr/bin/env python3
"""
Картинки вкладки «Сборка 3D» (docs/wiring.html) → docs/assembly/3d/:
  shield_top.jpg, shield_bot.jpg — текстуры шилда для 3D-сцены (рендер KiCad сверху и снизу, ровно по краю платы);
  shield_iso.jpg                 — шилд в 3D (рендер KiCad);
  asm_ok/rot/flip/under.jpg      — снимки 3D-сцены страницы в четырёх положениях Discovery (headless Chrome).

  ~/.platformio/penv/bin/python tools/docs_gen/asm3d_shots.py      (нужны KiCad 10, Google Chrome, Pillow, интернет —
                                                                    three.js страница берёт с CDN)
Сначала пересобрать страницу: python3 tools/docs_gen/wiring_html.py
"""
import os, subprocess, tempfile
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'docs', 'assembly', '3d')
PCB = os.path.join(ROOT, 'hardware', 'shield', 'els_shield.kicad_pcb')
KICAD = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'


def kicad(tmp):
    for side, w, h, extra, name in (('top', 1200, 1576, [], 'top'), ('bottom', 1200, 1576, [], 'bot'),
                                     ('top', 1400, 1000, ['--rotate', '-50,0,30', '--perspective'], 'iso')):
        png = os.path.join(tmp, name + '.png')
        subprocess.run([KICAD, 'pcb', 'render', '-o', png, '-w', str(w), '-h', str(h), '--side', side,
                        '--background', 'opaque', '--quality', 'high', *extra, PCB], check=True, capture_output=True)
        im = Image.open(png).convert('RGB')
        if name == 'iso':
            im.save(os.path.join(OUT, 'shield_iso.jpg'), quality=85)
        else:                                   # рендер сверху/снизу — ровно по краю платы 96 × 126 мм
            im.resize((1024, 1344), Image.LANCZOS).save(os.path.join(OUT, f'shield_{name}.jpg'), quality=86)


def chrome(tmp):
    page = 'file://' + os.path.join(ROOT, 'docs', 'wiring.html')
    for m in ('ok', 'rot', 'flip', 'under'):
        png = os.path.join(tmp, m + '.png')
        subprocess.run([CHROME, '--headless=new', '--disable-gpu-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                        '--allow-file-access-from-files', '--hide-scrollbars', '--window-size=1200,850',
                        '--virtual-time-budget=15000', f'--screenshot={png}', f'{page}#asm-{m}-shot'],
                       check=True, capture_output=True, timeout=120)
        Image.open(png).convert('RGB').save(os.path.join(OUT, f'asm_{m}.jpg'), quality=84)
        print('  asm_' + m)


def main():
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        kicad(tmp)
        print('KiCad: shield_top, shield_bot, shield_iso')
        chrome(tmp)
    print('готово:', OUT)


if __name__ == '__main__':
    main()

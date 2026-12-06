#!/usr/bin/env python3
"""Список деталей шилда (bom.csv и bom.md) из design.py. Запуск: python3 hardware/shield/gen_bom.py"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design

HERE = os.path.dirname(os.path.abspath(__file__))

# Что покупать — человеческие названия
BUY = {
    'Connector_PinHeader_2.54mm:PinHeader_2x25_P2.54mm_Vertical': 'Гнездо (female) 2×25, шаг 2.54 мм, прямое — под Discovery',
    'Resistor_SMD:R_0805_2012Metric': 'Резистор SMD 0805, 5 %',
    'Capacitor_SMD:C_0805_2012Metric': 'Конденсатор керамический SMD 0805, X7R, 16 В и выше',
    'Capacitor_SMD:C_1206_3216Metric': 'Конденсатор керамический SMD 1206, X5R',
    'Package_TO_SOT_SMD:SOT-23': 'Транзистор NPN SMD SOT-23 (MMBT3904, маркировка 1A; аналог MMBT2222A)',
    'Diode_SMD:D_SOD-123': 'Диод Шоттки SOD-123, 1 А 40 В (B5819W или 1N5819W); полоска на корпусе — катод',
    'Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical': 'Вилка IDC 2×5 в корпусе (box header), шаг 2.54 мм, прямая',
    'MountingHole:MountingHole_3.2mm_M3': 'Отверстие под винт M3 (не деталь)',
}


def buy_name(fp):
    if fp in BUY:
        return BUY[fp]
    if 'KK-254' in fp:
        n = int(fp.split('_1x')[1][:2])
        return f'Вилка {n} конт., шаг 2.54 мм, прямая, с защёлкой (KF2510-{n}P / Molex KK-254) + ответная часть'
    return fp


# ---- Таблица SMD для запайки ----
PKG = {'R_0805': '0805', 'C_0805': '0805', 'C_1206': '1206', 'SOT-23': 'SOT-23', 'SOD-123': 'SOD-123'}


def pkg(fp):
    return next((v for k, v in PKG.items() if k in fp), None)


def buy_qty(n):
    """С запасом: SMD теряются и улетают из пинцета — +3 шт. и до десятка (продают лентой по 10/50/100)."""
    return -(-(n + 3) // 10) * 10


def cap_units(v):
    """'1nF' / '22uF 10V' → (pF, nF, µF) строками."""
    m = re.match(r'([\d.]+)\s*(p|n|u)F', v)
    x = float(m.group(1)) * {'p': 1, 'n': 1e3, 'u': 1e6}[m.group(2)]     # в пФ
    f = lambda y: f'{y:,.0f}'.replace(',', '\u202f') if y >= 1 else f'{y:g}'.replace('.', ',')
    return f(x), f(x / 1e3), f(x / 1e6)


def code3(x, unit_exp=0):
    """Трёхзначный код: 2 цифры и число нулей (102 = 10·10² …). x — в пФ (конденсатор) или Ом (резистор)."""
    x = int(round(x)); e = 0
    while x >= 100:
        x //= 10; e += 1
    return f'{x:02d}{e}' if x >= 10 else f'{x}R0'


def ohms(v):
    return float(v[:-1]) * 1000 if v.endswith('k') else float(v)


def cap_role(p):
    nets = set(p['pins'].values())
    if '+5V' in nets:
        return 'фильтр питания +5 В' + (' (большой, под Discovery)' if 'u' in p['value'] else '')
    if '+3V' in nets:
        return 'фильтр питания +3,3 В'
    return 'от помех: ' + p['note'].rstrip(' AB')


def res_role(p):
    n = p['note']
    if n.startswith('подтяжка'):
        return 'подтяжка входа к +3,3 В'
    if n.startswith('база'):
        return 'в базу ключа'
    return n


def smd_md():
    smd = [p for p in design.PARTS if pkg(p['fp'])]
    out = ['\n## SMD для запайки\n',
           f'Всё, что паяется на поверхность: {len(smd)} шт. Порядок пайки — от низких к высоким: резисторы и '
           'конденсаторы 0805 → SOT-23 и SOD-123 → C8 1206; потом штыревые разъёмы. На ленте SMD-конденсаторы '
           'подписаны кодом (102, 103 …), на самих корпусах кода нет — не смешивать ленты. «Купить» — с запасом на '
           'потерю (+3 шт., до десятка).\n',
           '### Конденсаторы (керамика)\n',
           '| Позиции | Кол-во | Купить | Корпус | pF | nF | µF | Код | Диэлектрик, напряжение | Назначение |',
           '|---|---|---|---|---|---|---|---|---|---|']
    groups = {}
    for p in smd:
        if p['ref'][0] == 'C':
            groups.setdefault((p['value'], pkg(p['fp'])), []).append(p)
    for (v, pk), ps in sorted(groups.items(), key=lambda kv: float(cap_units(kv[0][0])[0].replace('\u202f', ''))):
        pf, nf, uf = cap_units(v)
        diel = '16 В и выше, X7R' if pk == '0805' else 'X5R, 10 В и выше, высота ≤ 1,8 мм'
        roles = '; '.join(dict.fromkeys(cap_role(p) for p in ps))
        out.append(f'| {" ".join(p["ref"] for p in ps)} | {len(ps)} | {buy_qty(len(ps))} | {pk} | {pf} | {nf} | {uf} | '
                   f'{code3(float(pf.replace("\u202f", "")))} | {diel} | {roles} |')
    out += ['\n### Резисторы\n', '| Позиции | Кол-во | Купить | Корпус | Номинал | Код | Назначение |',
            '|---|---|---|---|---|---|---|']
    groups = {}
    for p in smd:
        if p['ref'][0] == 'R':
            groups.setdefault(p['value'], []).append(p)
    for v, ps in sorted(groups.items(), key=lambda kv: ohms(kv[0])):
        refs = sorted((p['ref'] for p in ps), key=lambda r: int(r[1:]))
        roles = '; '.join(dict.fromkeys(res_role(p) for p in ps))
        out.append(f'| {" ".join(refs)} | {len(ps)} | {buy_qty(len(ps))} | 0805, 5 %, 1/8 Вт | {v.replace("k", " кОм") if "k" in v else v + " Ом"} | '
                   f'{code3(ohms(v))} | {roles} |')
    out += ['\n### Транзисторы и диод\n', '| Позиции | Кол-во | Купить | Корпус | Деталь | Как ставить |',
            '|---|---|---|---|---|---|']
    q = [p for p in smd if p['ref'][0] == 'Q']
    d = [p for p in smd if p['ref'][0] == 'D']
    out.append(f'| {" ".join(p["ref"] for p in q)} | {len(q)} | {buy_qty(len(q))} | SOT-23 | NPN MMBT3904 (на корпусе 1A); '
               'аналог MMBT2222A (1P) | три вывода — однозначно, по площадкам; ключи драйверов и зуммера |')
    out.append(f'| {" ".join(p["ref"] for p in d)} | {len(d)} | 2 | SOD-123 | Шоттки B5819W / 1N5819W, 1 А 40 В | '
               'полоска на корпусе (катод) — к закрытому концу рамки на шелкографии (вертикальная черта, площадка 1); питание Discovery от блока 5 В |')
    return '\n'.join(out) + '\n'


def main():
    groups = {}
    for p in design.PARTS:
        if p['ref'].startswith('H'):
            continue
        key = (buy_name(p['fp']), p['value'] if not p['ref'].startswith('J') or p['ref'] in ('J1', 'J2') else '')
        groups.setdefault(key, []).append(p['ref'])
    rows = sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1]))
    with open(os.path.join(HERE, 'bom.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Количество', 'Деталь', 'Номинал', 'Позиции'])
        for (name, val), refs in rows:
            w.writerow([len(refs), name, val, ' '.join(refs)])
    with open(os.path.join(HERE, 'bom.md'), 'w', encoding='utf-8') as f:
        f.write('# Список деталей шилда\n\nСгенерировано `gen_bom.py` из `design.py`.\n\n')
        f.write('| Кол-во | Деталь | Номинал | Позиции |\n|---|---|---|---|\n')
        for (name, val), refs in rows:
            f.write(f'| {len(refs)} | {name} | {val} | {" ".join(refs)} |\n')
        f.write(smd_md())
    print('bom.csv, bom.md —', sum(len(r) for _, r in rows), 'деталей')


if __name__ == '__main__':
    main()

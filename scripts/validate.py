import json, re
from pathlib import Path
r = Path(__file__).resolve().parents[1]
blocks = json.loads((r/'catalog/blocks.json').read_text())
rows = json.loads((r/'catalog/curriculum.json').read_text())
langs = json.loads((r/'catalog/languages.json').read_text())
ESTADOS = {'planificada', 'borrador', 'revisada', 'publicada'}
ids = [x['id'] for x in rows]; assert len(ids) == len(set(ids)), 'IDs duplicados'
for x in rows: assert x['status'] in ESTADOS, f"estado inválido en {x['id']}"
for b in blocks:
    rr = [x for x in rows if x['block'] == b['id']]
    assert len(rr) == b['count'], f"conteo distinto en {b['id']}"
    assert [x['number'] for x in rr] == list(range(1, len(rr)+1)), f"numeración no consecutiva en {b['id']}"
    d = r/'curriculum'/b['track']/b['id']
    assert '<!-- nav:inicio -->' in (d/'README.md').read_text(), f"falta navegación en {b['id']}"
    for x in rr:
        f = d/f"{x['number']:03}.md"; assert f.is_file(), f
        assert '<!-- nav:inicio -->' in f.read_text(), f'falta navegación en {f}'
assert sum(b['count'] for b in blocks) == len(rows)
assert {b['track'] for b in blocks if b['track'] != 'core'} == {l['code'] for l in langs}, 'lenguas y bloques no coinciden'
# cifras de la documentación sincronizadas con el catálogo
readme = (r/'README.md').read_text()
fig = f"{len(langs)} itinerarios · {len(blocks)} bloques · {len(rows):,}".replace(',', '.')
assert fig in readme, 'README con cifras desactualizadas: ejecutar scripts/build_docs.py'
published = [x for x in rows if x['status'] in ('borrador', 'revisada', 'publicada')]
assert not published or '0 desarrolladas' not in readme, 'README declara 0 desarrolladas con clases avanzadas'
# SVG y enlaces relativos
for s in ['portada', 'estructura', 'flujo-clase', 'estados', 'niveles']: assert (r/f'assets/{s}.svg').is_file(), s
broken = []
for p in r.rglob('*.md'):
    if '.git' in p.parts: continue
    for m in re.finditer(r'\]\(([^)#\s]+)(?:#[^)]*)?\)', p.read_text()):
        l = m.group(1)
        if l.startswith(('http', 'mailto')): continue
        if not (p.parent/l).exists(): broken.append(f'{p.relative_to(r)} -> {l}')
assert not broken, 'enlaces rotos:\n' + '\n'.join(broken[:20])
print(f'{len(blocks)} bloques, {len(rows)} fichas: estructura, navegación, enlaces y cifras válidos')

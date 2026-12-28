import json, re
from pathlib import Path
r = Path(__file__).resolve().parents[1]
blocks = json.loads((r/'catalog/blocks.json').read_text())
rows = json.loads((r/'catalog/curriculum.json').read_text())
langs = json.loads((r/'catalog/languages.json').read_text())
ESTADOS = {'planificada', 'en investigación', 'en desarrollo', 'borrador', 'pendiente de revisión', 'revisada técnicamente', 'revisada lingüísticamente', 'revisada pedagógicamente', 'validada', 'completa', 'publicada', 'requiere actualización'}
atlas = json.loads((r/'catalog/atlas.json').read_text())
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
published = [x for x in rows if x['status'] != 'planificada']
assert not published or '0 desarrolladas' not in readme, 'README declara 0 desarrolladas con clases avanzadas'
# atlas: cada itinerario del catálogo está registrado y no hay nombres repetidos
assert {a['code'] for a in atlas if a['code']} == {l['code'] for l in langs}, 'atlas e itinerarios no coinciden'
names = [a['name'] for a in atlas]; assert len(names) == len(set(names)), 'nombres duplicados en el atlas'
assert all(a['registro'] in ('itinerario desarrollado', 'itinerario planificado', 'solo atlas') for a in atlas)
assert all(a['registro'] != 'solo atlas' or a['code'] is None for a in atlas)
roles = json.loads((r/'catalog/roles.json').read_text()); certs = json.loads((r/'catalog/certificaciones.json').read_text())
assert len({x['rol'] for x in roles}) == len(roles) == 32, 'roles'
assert len({x['nombre'] for x in certs}) == len(certs), 'certificaciones duplicadas'
assert all(x['fuente_oficial'] or x['estado'] == 'por verificar con fuente oficial' for x in certs), 'certificación con datos sin fuente'
for f in ['docs/ROLES.md', 'docs/AUDITORIA-DE-CONTENIDO.md', 'docs/ALCANCE.md', 'docs/GOBERNANZA.md', 'docs/GUIA-DEL-ESTUDIANTE.md', 'docs/GUIA-DEL-FORMADOR.md', 'docs/METODOLOGIA.md', 'docs/COMPETENCIAS.md', 'docs/ESTANDARES-DE-EVIDENCIA.md', 'docs/MATRIZ-DE-COBERTURA.md', 'docs/PROGRAMA.md', 'docs/SEGURIDAD-Y-LIMITES.md', 'docs/VALIDACION.md', 'INSTALL.md', 'SUPPORT.md', 'SECURITY.md', 'CODE_OF_CONDUCT.md', 'CITATION.cff', 'DATA_LICENSES.md', 'ASSET_LICENSES.md', 'THIRD_PARTY_NOTICES.md', 'TRADEMARKS.md', 'LICENSING_AUDIT.md', 'assets/docs/alcance.svg', 'docs/CERTIFICACIONES.md', 'docs/PROPUESTA-BLOQUES.md', 'docs/ARQUITECTURA.md', 'STATUS.md', 'PROMPT-MAESTRO.md', 'docs/ATLAS.md', 'docs/ALCANCE-AMPLIADO.md', 'docs/DECISIONES.md']: assert (r/f).is_file(), f
fuentes = json.loads((r/'catalog/fuentes.json').read_text()); fid = {x['id'] for x in fuentes}
assert len(fid) == len(fuentes), 'fuentes duplicadas'
assert all(x['url'].startswith('https://') and x['fecha_de_consulta'] and x['estado'].startswith('localizada') for x in fuentes), 'fuente sin URL, fecha o con estado no permitido'
assert all(i in fid for a in atlas for i in a.get('fuentes_localizadas', [])), 'atlas cita una fuente inexistente'
for f in ['docs/REGISTRO-DE-FUENTES.md', 'docs/ANALISIS-CURRICULAR.md']: assert (r/f).is_file(), f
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

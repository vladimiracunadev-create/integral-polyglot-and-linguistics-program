import json, re, unittest
from pathlib import Path

R = Path(__file__).resolve().parents[1]
load = lambda f: json.loads((R/f).read_text())
BLOCKS, ROWS, LANGS, ATLAS = load('catalog/blocks.json'), load('catalog/curriculum.json'), load('catalog/languages.json'), load('catalog/atlas.json')
ROLES, CERTS = load('catalog/roles.json'), load('catalog/certificaciones.json')
ESTADOS = {'planificada', 'en investigación', 'en desarrollo', 'borrador', 'pendiente de revisión', 'revisada técnicamente',
           'revisada lingüísticamente', 'revisada pedagógicamente', 'validada', 'completa', 'publicada', 'requiere actualización'}


class Catalogo(unittest.TestCase):
    def test_ids_unicos(self):
        ids = [r['id'] for r in ROWS]; self.assertEqual(len(ids), len(set(ids)))

    def test_id_coherente_con_bloque_y_numero(self):
        for r in ROWS: self.assertEqual(r['id'], f"{r['block']}-{r['number']:03}")

    def test_numeracion_independiente_desde_001(self):
        for b in BLOCKS:
            nums = [r['number'] for r in ROWS if r['block'] == b['id']]
            self.assertEqual(nums, list(range(1, b['count']+1)), b['id'])

    def test_tamano_variable_no_fijo(self):
        self.assertGreater(len({b['count'] for b in BLOCKS}), 3)

    def test_estados_validos(self):
        for r in ROWS: self.assertIn(r['status'], ESTADOS)

    def test_ninguna_clase_declarada_desarrollada(self):
        # compuerta de aprobación: hasta que el propietario apruebe, todas siguen planificadas
        self.assertTrue(all(r['status'] == 'planificada' for r in ROWS))

    def test_archivos_de_fichas_y_navegacion(self):
        for r in ROWS:
            f = R/'curriculum'/r['track']/r['block']/f"{r['number']:03}.md"
            self.assertTrue(f.is_file(), f)
            self.assertIn('<!-- nav:inicio -->', f.read_text())

    def test_fichas_no_se_presentan_como_clases(self):
        for r in ROWS[:50]:
            txt = (R/'curriculum'/r['track']/r['block']/f"{r['number']:03}.md").read_text()
            self.assertIn('No es una clase desarrollada', txt)


class Atlas(unittest.TestCase):
    def test_itinerarios_coinciden_con_lenguas(self):
        self.assertEqual({a['code'] for a in ATLAS if a['code']}, {l['code'] for l in LANGS})

    def test_solo_atlas_sin_codigo_ni_datos_inventados(self):
        for a in ATLAS:
            if a['registro'] == 'solo atlas':
                self.assertIsNone(a['code']); self.assertNotIn('hablantes', a)

    def test_nombres_unicos(self):
        n = [a['name'] for a in ATLAS]; self.assertEqual(len(n), len(set(n)))


class RecursosPendientes(unittest.TestCase):
    def test_roles(self):
        self.assertEqual(len(ROLES), 32)

    def test_certificaciones_sin_datos_no_verificados(self):
        for c in CERTS:
            self.assertEqual(c['estado'], 'por verificar con fuente oficial')
            self.assertIsNone(c['costo_referencial']); self.assertIsNone(c['fuente_oficial'])


class Documentacion(unittest.TestCase):
    def test_readme_cifras(self):
        txt = (R/'README.md').read_text()
        self.assertIn(f"{len(LANGS)} itinerarios · {len(BLOCKS)} bloques", txt)

    def test_enlaces_relativos(self):
        rotos = []
        for p in R.rglob('*.md'):
            if '.git' in p.parts: continue
            for m in re.finditer(r'\]\(([^)#\s]+)(?:#[^)]*)?\)', p.read_text()):
                l = m.group(1)
                if not l.startswith(('http', 'mailto')) and not (p.parent/l).exists(): rotos.append((str(p), l))
        self.assertEqual(rotos, [])

    def test_visor_contiene_todas_las_clases(self):
        html = (R/'index.html').read_text()
        self.assertEqual(html.count('"b":"'), len(ROWS))


if __name__ == '__main__':
    unittest.main()

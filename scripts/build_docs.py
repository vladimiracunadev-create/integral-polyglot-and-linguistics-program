#!/usr/bin/env python3
"""Genera README, índices, SVG, documentación y navegación a partir de catalog/.
Idempotente: ejecutar y luego `git diff --exit-code` no debe mostrar cambios."""
import json, re, html, subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[1]
blocks = json.loads((R/'catalog/blocks.json').read_text())
rows = json.loads((R/'catalog/curriculum.json').read_text())
langs = json.loads((R/'catalog/languages.json').read_text())
roles = json.loads((R/'catalog/roles.json').read_text())
certs = json.loads((R/'catalog/certificaciones.json').read_text())
fuentes = json.loads((R/'catalog/fuentes.json').read_text())
FID = {x['id']: x for x in fuentes}
atlas = json.loads((R/'catalog/atlas.json').read_text())
ATLAS_ONLY = [a for a in atlas if a['registro'] == 'solo atlas']
N_ATLAS = len(ATLAS_ONLY)
N_ATLAS_GRP = sum(1 for a in ATLAS_ONLY if a['tipo'] != 'lengua')
N_ATLAS_LANG = N_ATLAS - N_ATLAS_GRP
ATXT = f'{N_ATLAS_LANG} lenguas (+ {N_ATLAS_GRP} grupos por especificar)'
VERSION = (R/'VERSION').read_text().strip()
REPO = 'vladimiracunadev-create/integral-polyglot-and-linguistics-program'
PAGES = 'https://vladimiracunadev-create.github.io/integral-polyglot-and-linguistics-program/'

def n(x): return f'{x:,}'.replace(',', '.')
by_block = {b['id']: [r for r in rows if r['block'] == b['id']] for b in blocks}
core = [b for b in blocks if b['track'] == 'core']
lang_blocks = {l['code']: [b for b in blocks if b['track'] == l['code']] for l in langs}
N_BLOCKS, N_ROWS, N_LANGS = len(blocks), len(rows), len(langs)
N_CORE_ROWS = sum(b['count'] for b in core)
N_LANG_ROWS = N_ROWS - N_CORE_ROWS
LEVELS = ['Inicio', 'Básico', 'Intermedio', 'Intermedio avanzado', 'Avanzado', 'Dominio']
GROUPS = [
 ('A1–C2', 'Referencia MCER (orientativa)', '#1d4ed8'),
 ('progresión propia', 'Progresión propia de la lengua', '#0f766e'),
 ('contextual y comunitaria', 'Contextual y comunitaria', '#b45309'),
 ('lectura histórica', 'Lectura histórica y filología', '#7c3aed'),
]
GCOLOR = {g[0]: g[2] for g in GROUPS}
CAVEAT = {
 'A1–C2': 'Los bloques se relacionan de forma **orientativa** con el MCER (A1–C2). No equivalen a un nivel certificado ni a un examen concreto.',
 'progresión propia': 'Progresión **propia de la lengua y su escritura**. No se declaran equivalencias con exámenes oficiales (por ejemplo HSK, JLPT o TOPIK) sin fuentes oficiales.',
 'contextual y comunitaria': 'Requiere **participación y autoridad comunitaria**, consentimiento y grafemarios contextualizados. Nada se publica sin validación de hablantes de la variedad.',
 'lectura histórica': 'Prioriza **lectura histórica y filología**; no se plantea como lengua de conversación cotidiana.',
}
CAVEAT_CSG = 'Lengua **visogestual**: exige video, espacio signante e interacción con referentes sordos competentes. La escritura no sustituye a las señas ni se enseña con pronunciación oral.'

def write(path, text):
    p = R/path; p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_text() != text: p.write_text(text)

def esc(s): return html.escape(s, quote=True)
def rel(frm, to):
    import os
    return os.path.relpath(R/to, (R/frm).parent).replace('\\', '/')

# ---------------------------------------------------------------- SVG
FONT = "font-family='Segoe UI, Helvetica, Arial, sans-serif'"
def svg(w, h, title, desc, body, bg='#0f2a43'):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' {FONT} role='img'>"
            f"<title>{esc(title)}</title><desc>{esc(desc)}</desc>"
            f"<defs><marker id='a' viewBox='0 0 10 10' refX='8' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill='#94a3b8'/></marker></defs>"
            f"<rect width='{w}' height='{h}' rx='14' fill='{bg}'/>{body}</svg>\n")
def t(x, y, s, size=16, fill='#fff', weight=400, anchor='middle'):
    return f"<text x='{x}' y='{y}' text-anchor='{anchor}' font-size='{size}' font-weight='{weight}' fill='{fill}'>{esc(str(s))}</text>"
def box(x, y, w, h, fill='#fff', op='.08', stroke='#64748b', rx=12):
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' fill='{fill}' fill-opacity='{op}' stroke='{stroke}' stroke-opacity='.6'/>"

def svg_portada():
    b = t(480, 60, 'Programa Integral de Poliglotismo y Lingüística', 30, weight=700)
    b += t(480, 96, 'Lenguas humanas desde cero hasta dominio, estudio e investigación', 18, '#bae6fd')
    b += t(480, 124, 'No es un curso de lenguajes de programación', 15, '#94a3b8')
    cards = [(N_LANGS, 'itinerarios de lengua'), (N_BLOCKS, 'bloques'), (n(N_ROWS), 'clases planificadas'), (0, 'clases desarrolladas')]
    for i, (v, l) in enumerate(cards):
        x = 40 + i*222
        b += box(x, 148, 208, 84, stroke='#38bdf8') + t(x+104, 192, v, 38, weight=700) + t(x+104, 218, l, 16, '#cbd5e1')
    for i, l in enumerate(langs):
        c = GCOLOR[l['reference']]; x = 40 + (i % 11)*80; y = 256 + (i//11)*50
        b += f"<g><title>{esc(l['name'])}</title><rect x='{x}' y='{y}' width='72' height='40' rx='9' fill='{c}'/>{t(x+36, y+26, l['code'], 17, weight=700)}</g>"
    for i, (_, name, c) in enumerate(GROUPS):
        x = 40 + i*225
        b += f"<rect x='{x}' y='410' width='14' height='14' rx='3' fill='{c}'/>" + t(x+22, 422, name, 12, '#cbd5e1', anchor='start')
    return svg(960, 440, 'Programa Integral de Poliglotismo y Lingüística',
               f'{N_LANGS} itinerarios de lengua, {N_BLOCKS} bloques y {N_ROWS} clases planificadas; ninguna desarrollada todavía.', b)

def svg_estructura():
    b = t(480, 40, 'Cómo está armado el programa', 24, weight=700)
    b += box(340, 60, 280, 56, '#0ea5e9', '.25', '#38bdf8') + t(480, 94, 'Programa', 20, weight=700)
    b += box(60, 170, 330, 100, '#1d4ed8', '.25', '#60a5fa') + t(225, 202, 'Núcleo común', 20, weight=700) + t(225, 228, f'{len(core)} bloques · {N_CORE_ROWS} clases', 15, '#cbd5e1') + t(225, 250, 'lingüística y aprendizaje', 13, '#94a3b8')
    b += box(570, 170, 330, 100, '#0f766e', '.25', '#2dd4bf') + t(735, 202, f'{N_LANGS} itinerarios de lengua', 20, weight=700) + t(735, 228, f'6 bloques cada uno · {n(N_LANG_ROWS)} clases', 15, '#cbd5e1') + t(735, 250, 'un itinerario por lengua', 13, '#94a3b8')
    b += "<path d='M440 116L225 168' stroke='#94a3b8' stroke-width='2' marker-end='url(#a)' fill='none'/><path d='M520 116L735 168' stroke='#94a3b8' stroke-width='2' marker-end='url(#a)' fill='none'/>"
    b += box(120, 320, 330, 90, '#7c3aed', '.25', '#a78bfa') + t(285, 352, 'Bloque', 20, weight=700) + t(285, 378, 'un nivel o un tema, con su guía', 14, '#cbd5e1')
    b += box(510, 320, 330, 90, '#b45309', '.25', '#fbbf24') + t(675, 352, 'Clase', 20, weight=700) + t(675, 378, 'numerada 001, 002… dentro de su bloque', 14, '#cbd5e1')
    b += "<path d='M225 270L260 318' stroke='#94a3b8' stroke-width='2' marker-end='url(#a)' fill='none'/><path d='M735 270L340 318' stroke='#94a3b8' stroke-width='2' marker-end='url(#a)' fill='none'/><path d='M450 365L508 365' stroke='#94a3b8' stroke-width='2' marker-end='url(#a)' fill='none'/>"
    b += t(480, 440, 'ID de clase = código del bloque + número · ejemplo: en-02-003', 15, '#bae6fd')
    return svg(960, 470, 'Estructura del programa', 'Programa, con núcleo común e itinerarios de lengua; cada uno con bloques; cada bloque con clases numeradas desde 001.', b)

def svg_flujo():
    steps = [('1', 'Preparar', 'objetivo y\nprerrequisitos'), ('2', 'Recibir', 'explicación, audio\no video con\ntranscripción'), ('3', 'Ver ejemplos', 'graduados, de\nlo simple a\nlo complejo'),
             ('4', 'Practicar', '5+ ejercicios\nresueltos'), ('5', 'Producir', 'hablar, señar\no escribir'), ('6', 'Evaluar', 'por destreza,\ncon criterios'), ('7', 'Repasar', 'SRS y\nportafolio')]
    b = t(480, 40, 'Qué ocurre en cada clase (diseño objetivo)', 24, weight=700)
    for i, (num, ti, tx) in enumerate(steps):
        x = 24 + i*134
        b += box(x, 70, 122, 190, '#0ea5e9', '.18', '#38bdf8') + f"<circle cx='{x+61}' cy='104' r='20' fill='#0ea5e9'/>" + t(x+61, 111, num, 20, weight=700) + t(x+61, 154, ti, 17, weight=700)
        for j, ln in enumerate(tx.split('\n')): b += t(x+61, 184+j*20, ln, 13, '#cbd5e1')
        if i < 6: b += f"<path d='M{x+122} 165L{x+134} 165' stroke='#94a3b8' stroke-width='2' marker-end='url(#a)'/>"
    b += box(24, 290, 912, 70, '#fff', '.06', '#64748b') + t(480, 318, 'Cada clase desarrollada cierra con: glosario simple y formal · fuentes trazables · prácticas autónomas', 15, '#e2e8f0')
    b += t(480, 342, 'actividades por edad · accesibilidad · declaración de incertidumbres', 15, '#94a3b8')
    b += t(480, 392, 'Hoy ninguna clase tiene este contenido: las 2.105 son fichas planificadas.', 15, '#fbbf24', 700)
    return svg(960, 420, 'Ciclo de estudio de una clase', 'Siete pasos: preparar, recibir, ver ejemplos, practicar, producir, evaluar y repasar.', b)

def svg_estados():
    st = [('planificada', 'Ficha con título y\nresultado esperado', '#64748b', f'{n(N_ROWS)} hoy'), ('borrador', 'Contenido escrito,\nsin revisión externa', '#b45309', '0 hoy'),
          ('revisada', 'Revisada por hablantes\ny lingüistas', '#0369a1', '0 hoy'), ('publicada', 'Cumple el estándar\ny pasa validadores', '#15803d', '0 hoy')]
    b = t(480, 40, 'Estados de una clase', 24, weight=700)
    for i, (nm, tx, c, cnt) in enumerate(st):
        x = 36 + i*232
        b += f"<rect x='{x}' y='70' width='212' height='170' rx='12' fill='{c}' fill-opacity='.28' stroke='{c}'/>" + t(x+106, 108, nm, 22, weight=700)
        for j, ln in enumerate(tx.split('\n')): b += t(x+106, 142+j*22, ln, 14, '#e2e8f0')
        b += t(x+106, 214, cnt, 18, '#fbbf24', 700)
        if i < 3: b += f"<path d='M{x+212} 155L{x+232} 155' stroke='#94a3b8' stroke-width='2' marker-end='url(#a)'/>"
    b += t(480, 285, 'Una ficha NO es una clase terminada. Solo “publicada” puede presentarse como clase desarrollada.', 16, '#bae6fd')
    return svg(960, 310, 'Estados de una clase', 'Planificada, borrador, revisada y publicada.', b)

def svg_niveles():
    b = t(480, 40, 'Seis bloques por lengua (la cantidad de clases varía)', 24, weight=700)
    cols = ['#0ea5e9', '#06b6d4', '#14b8a6', '#22c55e', '#eab308', '#f97316']
    for i, lv in enumerate(LEVELS):
        cnts = sorted({lang_blocks[l['code']][i]['count'] for l in langs})
        x = 30 + i*152; h = 70 + i*28
        b += f"<rect x='{x}' y='{285-h}' width='140' height='{h}' rx='10' fill='{cols[i]}' fill-opacity='.85'/>"
        b += t(x+70, 285-h+30, f'{i+1}', 26, weight=700) + t(x+70, 285-h+54, lv, 13 if len(lv) > 12 else 15, weight=700)
        b += t(x+70, 310, f'{cnts[0]}–{cnts[-1]} clases' if len(cnts) > 1 else f'{cnts[0]} clases', 13, '#cbd5e1')
    b += t(480, 345, 'Rango real de clases por bloque según el catálogo. Orientativo respecto del MCER; sin equivalencias oficiales.', 14, '#94a3b8')
    return svg(960, 365, 'Niveles por lengua', 'Inicio, Básico, Intermedio, Intermedio avanzado, Avanzado y Dominio, con el rango de clases por bloque.', b)

# ---------------------------------------------------------------- cabeceras
def badges(frm):
    p = lambda x: rel(frm, x)
    return ' '.join([
     f"[![versión](https://img.shields.io/badge/versión-{VERSION}-e67e22?style=flat-square)]({p('CHANGELOG.md')})",
     f"[![clases](https://img.shields.io/badge/clases%20planificadas-{N_ROWS}-1d4ed8?style=flat-square)]({p('curriculum/INDEX.md')})",
     f"[![desarrolladas](https://img.shields.io/badge/desarrolladas-0-b91c1c?style=flat-square)]({p('docs/ESTADOS.md')})",
     f"[![contenido](https://img.shields.io/badge/contenido-CC%20BY--SA%204.0-3fb950?style=flat-square)]({p('LICENSE-CONTENT.md')}) [![código](https://img.shields.io/badge/código-MIT-0f766e?style=flat-square)]({p('LICENSE')})"])
def navbar(frm):
    p = lambda x: rel(frm, x)
    return (f"[🏠 Inicio]({p('README.md')}) · [👋 Empieza aquí]({p('docs/EMPIEZA-AQUI.md')}) · [⚙️ Cómo funciona]({p('docs/COMO-FUNCIONA.md')}) · [📋 Clases]({p('curriculum/INDEX.md')}) · "
            f"[🧭 Rutas]({p('docs/RUTAS.md')}) · [📖 Docs]({p('docs/README.md')}) · [📚 Glosario]({p('docs/GLOSARIO.md')}) · [❓ FAQ]({p('docs/PREGUNTAS-FRECUENTES.md')})")
def header(frm, title, img=None):
    s = f"<!-- cabecera:inicio -->\n<div align=\"center\">\n\n# {title}\n\n**Programa Integral de Poliglotismo y Lingüística · {N_LANGS} itinerarios · {N_BLOCKS} bloques · {n(N_ROWS)} clases planificadas**\n\n{badges(frm)}\n\n{navbar(frm)}\n\n</div>\n\n---\n<!-- cabecera:fin -->\n\n"
    if img: s += f"![{title}]({rel(frm, img)})\n\n"
    return s
def footer(frm):
    return (f"\n---\n\n<sub>Material educativo en preparación: ninguna clase está desarrollada ni validada aún. No reemplaza docencia, certificación oficial ni acreditación profesional. "
            f"[Seguridad y límites]({rel(frm,'docs/SEGURIDAD-Y-LIMITES.md')}) · [Política de fuentes]({rel(frm,'docs/FUENTES.md')}) · [Estados]({rel(frm,'docs/ESTADOS.md')}) · [Ética y comunidades]({rel(frm,'docs/ETICA-Y-COMUNIDADES.md')}) · [Licencias]({rel(frm,'LICENSING_AUDIT.md')})</sub>\n")
def banner(slug, title, sub):
    b = f"<rect x='0' y='0' width='10' height='140' rx='4' fill='#38bdf8'/>" + t(40, 62, title, 30, weight=700, anchor='start') + t(40, 96, sub, 16, '#bae6fd', anchor='start')
    b += t(40, 124, f'Programa Integral de Poliglotismo y Lingüística · v{VERSION}', 13, '#94a3b8', anchor='start')
    write(f'assets/docs/{slug}.svg', svg(960, 140, title, sub, b))
def slugify(path): return re.sub(r'[^a-z0-9]+', '-', Path(path).stem.lower()).strip('-')
SUBS = {}
def doc(path, title, body, img=None):
    if img is None:
        sl = slugify(path); banner(sl, title, SUBS.get(sl, 'Documento del programa')); img = f'assets/docs/{sl}.svg'
    write(path, header(path, title, img) + body.strip('\n') + '\n' + footer(path))

def block_link(frm, b): return f"[{b['id']}]({rel(frm, f'curriculum/{b['track']}/{b['id']}/README.md')})"
def lname(b): return b['title'].split(': ')[-1] if b['track'] != 'core' else b['title']

# ---------------------------------------------------------------- tablas
def itin_table(frm):
    out = ['| Código | Lengua | Familia | Escritura | Referencia | Bloques (Inicio → Dominio) | Clases |', '|---|---|---|---|---|---|---:|']
    for g, _, _ in GROUPS:
        for l in [x for x in langs if x['reference'] == g]:
            bl = lang_blocks[l['code']]
            links = ' · '.join(f"[{i+1}]({rel(frm, f'curriculum/{l['code']}/{b['id']}/README.md')})" for i, b in enumerate(bl))
            out.append(f"| `{l['code']}` | **[{l['name']}]({rel(frm, f'curriculum/{l['code']}/README.md')})** | {l['family']} | {l['script']} | {l['reference']} | {links} | {sum(b['count'] for b in bl)} |")
    return '\n'.join(out)
def core_table(frm):
    out = ['| Bloque | Tema | Clases | Guía |', '|---|---|---:|---|']
    for b in core:
        out.append(f"| `{b['id']}` | **{b['title']}** | {b['count']} | [📘 Abrir]({rel(frm, f'curriculum/core/{b['id']}/README.md')}) |")
    return '\n'.join(out)

# ---------------------------------------------------------------- README
def readme():
    f = 'README.md'
    return f"""<div align="center">

# 🌍 Programa Integral de Poliglotismo y Lingüística

![Portada del programa](assets/portada.svg)

## **{N_LANGS} itinerarios · {N_BLOCKS} bloques · {n(N_ROWS)} clases planificadas · 0 desarrolladas**

**Aprendizaje de lenguas humanas desde nivel cero hasta dominio profesional e investigación.**
No trata de lenguajes de programación.

[![Validación](https://github.com/{REPO}/actions/workflows/validate.yml/badge.svg)](https://github.com/{REPO}/actions/workflows/validate.yml)
{badges(f)}

{navbar(f)}

[🌐 Visor en línea]({PAGES})

</div>

---

> [!IMPORTANT]
> **Estado honesto de la versión {VERSION}:** el programa está **diseñado y catalogado, no desarrollado**. Existen el catálogo, las {n(N_ROWS)} fichas, la navegación, el visor y el validador. **No existe ninguna clase redactada**, ni audio, ni herramienta de estudio. Una ficha no es una clase terminada. Ver [Estados](docs/ESTADOS.md).

> [!NOTE]
> **Programa aprobado el 2026-12-28.** Piloto: `core-01` y el itinerario de Inglés. **Aún no se redacta ninguna clase:** primero se investiga el inglés y se aprueban sus títulos. Detalle: [Aprobación](docs/APROBACION.md). El [prompt maestro](PROMPT-MAESTRO.md) vigente es más amplio que el catálogo: ver el [cotejo](docs/ALCANCE-AMPLIADO.md).

## 🎯 Qué es

Un currículo para aprender y estudiar lenguas humanas: **{N_LANGS} lenguas** (europeas, asiáticas, africanas, indígenas de Chile, una lengua de señas y una clásica) más un **núcleo común** de lingüística, aprendizaje, traducción, investigación y tecnología. Cada lengua tiene su propio itinerario, adaptado a su escritura y a su realidad, sin copiar el currículo del inglés.

## 🧱 Cómo se arma

![Estructura del programa](assets/estructura.svg)

| Pieza | Qué es | Cantidad | Ejemplo |
|---|---|---:|---|
| **Programa** | Todo el repositorio | 1 | — |
| **Núcleo común** | Temas válidos para cualquier lengua | {len(core)} bloques | `core-02` Fonética y fonología |
| **Itinerario** | El recorrido completo de **una** lengua | {N_LANGS} | `en` Inglés |
| **Bloque** | Un nivel (en un itinerario) o un tema (en el núcleo), con su guía | {N_BLOCKS} | `en-02` Inglés: Básico |
| **Clase** | Unidad de estudio; se numera desde 001 **dentro de su bloque** | {n(N_ROWS)} | `en-02-003` |

Reglas de numeración e IDs: la numeración **no es global**; cada bloque empieza en 001 y puede tener tantas clases como necesite. Los IDs son estables: si algo se mueve, se registra una migración explícita y no se borra nada.

![Seis bloques por lengua](assets/niveles.svg)

## 🔁 Cómo se procesa una clase

![Ciclo de estudio de una clase](assets/flujo-clase.svg)

Cuando una clase esté desarrollada, la persona estudiante recorre siempre los mismos siete pasos; la plantilla exacta está en [Estructura de una clase](docs/ESTRUCTURA-DE-CLASE.md). El detalle de **cómo se construye, revisa y publica** cada clase está en [Cómo funciona](docs/COMO-FUNCIONA.md).

```mermaid
flowchart LR
    A[Ficha planificada] --> B[Investigación por lengua]
    B --> C[Borrador]
    C --> D[Revisión de hablantes y lingüistas]
    D --> E[Validadores y revisión visual]
    E --> F[Publicada]
```

![Estados de una clase](assets/estados.svg)

## 📦 Qué existe hoy y qué falta

| Componente | Estado | Detalle |
|---|---|---|
| Catálogo (CSV y JSON) | ✅ Existe | [{n(N_ROWS)} fichas](catalog/curriculum.csv), [{N_BLOCKS} bloques](catalog/blocks.json), [{N_LANGS} lenguas](catalog/languages.json) |
| Fichas y guías de bloque | ✅ Existen (solo título y resultado esperado) | [Índice](curriculum/INDEX.md) |
| Navegación anterior / siguiente | ✅ Existe | En cada ficha y bloque |
| Visor offline | ✅ Existe (catálogo filtrable) | [`index.html`]({PAGES}) |
| Validador y CI | ✅ Existe | [`scripts/validate.py`](scripts/validate.py) |
| Clases desarrolladas (5.000 palabras, audio, ejercicios) | ❌ No existen | Esperan aprobación |
| Guías de bloque desarrolladas | ❌ No existen | Esperan aprobación |
| Lector, diccionario, SRS, ejercicios autocorregibles, portafolio, audio segmentado, tutor IA opcional | ❌ No implementados | [Herramientas](docs/HERRAMIENTAS.md) |
| Atlas con datos verificados | ❌ Solo nombres ({N_ATLAS_LANG} lenguas registradas más {N_ATLAS_GRP} grupos) | [Atlas](docs/ATLAS.md) |
| Fuentes verificadas | ❌ Ninguna consultada | [Fuentes candidatas](docs/FUENTES.md) |
| Revisión por hablantes y especialistas | ❌ Pendiente | [Ética y comunidades](docs/ETICA-Y-COMUNIDADES.md) |

## 🗺️ Núcleo común

{core_table(f)}

## 🌐 Itinerarios de lengua

{itin_table(f)}

Cada itinerario tiene su propia página con los seis bloques y las advertencias de la lengua. Las cifras y la lista de lenguas son una **reconstrucción propuesta**: no se recuperó el texto exacto de la propuesta anterior y deben aprobarse ([diferencias y pendientes](docs/APROBACION.md)).

## 🧭 Rutas de estudio

Diez rutas (principiante, inglés para TI, políglota, lingüista, traducción e interpretación, docencia, investigación, patrimonio, lengua de señas y profesional internacional), cada una con sus bloques concretos: [Rutas](docs/RUTAS.md).

## 📚 Documentación

| Para… | Lee |
|---|---|
| Empezar | [👋 Empieza aquí](docs/EMPIEZA-AQUI.md) |
| Entender cómo se arma y se procesa todo | [⚙️ Cómo funciona](docs/COMO-FUNCIONA.md) |
| Saber qué lleva cada clase | [🧩 Estructura de una clase](docs/ESTRUCTURA-DE-CLASE.md) · [📐 Estándar pedagógico](docs/ESTANDAR-PEDAGOGICO.md) |
| Saber qué es real y qué es plan | [🚦 Estados](docs/ESTADOS.md) · [📍 Estado actual](docs/ESTADO.md) · [🛠️ Herramientas](docs/HERRAMIENTAS.md) |
| Aprobar el programa | [✅ Aprobación](docs/APROBACION.md) · [🔎 Alcance ampliado](docs/ALCANCE-AMPLIADO.md) · [🗺️ Hoja de ruta](ROADMAP.md) · [📊 STATUS](STATUS.md) · [🧾 Decisiones](docs/DECISIONES.md) |
| Ver las lenguas, roles y certificaciones | [🌐 Atlas](docs/ATLAS.md) · [👥 Roles](docs/ROLES.md) · [🎓 Certificaciones](docs/CERTIFICACIONES.md) |
| Fuentes y currículos | [📎 Registro de fuentes](docs/REGISTRO-DE-FUENTES.md) · [🏫 Análisis curricular](docs/ANALISIS-CURRICULAR.md) |
| Ver qué falta | [🔍 Auditoría de contenido](docs/AUDITORIA-DE-CONTENIDO.md) · [🧱 Propuesta de bloques](docs/PROPUESTA-BLOQUES.md) |
| Entender el repositorio | [🏗️ Arquitectura](docs/ARQUITECTURA.md) |
| Adaptar por edad y accesibilidad | [♿ Accesibilidad y edades](docs/ACCESIBILIDAD-Y-EDADES.md) |
| Ética, consentimiento y comunidades | [🤝 Ética y comunidades](docs/ETICA-Y-COMUNIDADES.md) |
| Estudiar o enseñar | [🎒 Guía del estudiante](docs/GUIA-DEL-ESTUDIANTE.md) · [🧑‍🏫 Guía del formador](docs/GUIA-DEL-FORMADOR.md) · [🎯 Competencias](docs/COMPETENCIAS.md) · [🧪 Metodología](docs/METODOLOGIA.md) |
| Alcance y calidad | [🔭 Alcance](docs/ALCANCE.md) · [🗂️ Programa](docs/PROGRAMA.md) · [📏 Evidencia](docs/ESTANDARES-DE-EVIDENCIA.md) · [🧮 Cobertura](docs/MATRIZ-DE-COBERTURA.md) · [✔️ Validación](docs/VALIDACION.md) · [🏛️ Gobernanza](docs/GOBERNANZA.md) |
| Dudas | [❓ Preguntas frecuentes](docs/PREGUNTAS-FRECUENTES.md) · [📚 Glosario](docs/GLOSARIO.md) · [🛠️ Instalar](INSTALL.md) |
| Contribuir | [🤝 Contribuir](CONTRIBUTING.md) · [📝 Cambios](CHANGELOG.md) · [🧭 Prompt maestro](PROMPT-MAESTRO.md) |

## 🔧 Validar y regenerar

```bash
python3 scripts/validate.py      # valida catálogo, fichas, enlaces, navegación y cifras
python3 scripts/build_docs.py    # regenera README, índices, SVG y navegación desde catalog/
```

Las cifras de esta página salen del catálogo; no se editan a mano.

## 🤝 Comunidad

[Contribuir](CONTRIBUTING.md) · [Código de conducta](CODE_OF_CONDUCT.md) · [Soporte](SUPPORT.md) · [Seguridad del repositorio](SECURITY.md) · [Seguridad y límites](docs/SEGURIDAD-Y-LIMITES.md) · [Gobernanza](docs/GOBERNANZA.md) · [Roadmap](ROADMAP.md) · [Cambios](CHANGELOG.md) · [Citar](CITATION.cff)

## 📄 Licencia

**Código** (`scripts/`, `tests/`, visor) bajo [MIT](LICENSE). **Contenido** (catálogo, currículo, documentación y diagramas) bajo [CC BY-SA 4.0](LICENSE-CONTENT.md). Ver la [auditoría de licencias](LICENSING_AUDIT.md). Materiales de terceros, textos de comunidades y audios futuros conservan su licencia, consentimiento y autoridad comunitaria. [Datos](DATA_LICENSES.md) · [Recursos gráficos](ASSET_LICENSES.md) · [Terceros](THIRD_PARTY_NOTICES.md) · [Marcas](TRADEMARKS.md)

---

<div align="center">

**Hecho para quien quiere aprender lenguas y estudiar el lenguaje en serio, empezando desde donde esté.**

[⬆️ Empezar por el índice de clases](curriculum/INDEX.md) · [👋 ¿No sabes por dónde entrar?](docs/EMPIEZA-AQUI.md) · [🧭 Elige tu ruta](docs/RUTAS.md)

<br>

**¿Te resulta útil? ⭐ Dale una estrella al repo.**

[![GitHub stars](https://img.shields.io/github/stars/{REPO}?style=social)](https://github.com/{REPO}/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/{REPO}?style=social)](https://github.com/{REPO}/network/members)
[![Follow](https://img.shields.io/github/followers/vladimiracunadev-create?style=social&label=Follow)](https://github.com/vladimiracunadev-create)

<sub>Material educativo en preparación: no sustituye docencia, certificación oficial ni acreditación profesional.</sub>

Hecho con 🌍 y ☕ por [Vladimir Acuña](https://github.com/vladimiracunadev-create)

</div>
"""

# ---------------------------------------------------------------- INDEX y páginas de itinerario
def index_md():
    f = 'curriculum/INDEX.md'
    s = header(f, 'Índice de clases', 'assets/estructura.svg')
    s += f"Todas las clases están en estado **planificada**. Cada enlace lleva a la guía del bloque, que lista sus clases.\n\n## Núcleo común\n\n| Bloque | Tema | Clases |\n|---|---|---:|\n"
    for b in core: s += f"| {block_link(f,b)} | {b['title']} | {b['count']} |\n"
    s += "\n## Itinerarios de lengua\n\n| Lengua | " + ' | '.join(f"{i+1} {lv}" for i, lv in enumerate(LEVELS)) + " | Total |\n|---|" + '---:|'*7 + "\n"
    for l in langs:
        bl = lang_blocks[l['code']]
        s += f"| [{l['name']}]({rel(f, f'curriculum/{l['code']}/README.md')}) | " + ' | '.join(f"[{b['id']}]({rel(f, f'curriculum/{l['code']}/{b['id']}/README.md')}) ({b['count']})" for b in bl) + f" | {sum(b['count'] for b in bl)} |\n"
    s += f"\n**Total:** {n(N_ROWS)} clases en {N_BLOCKS} bloques.\n" + footer(f)
    write(f, s)

def itinerary_pages():
    for l in langs:
        f = f"curriculum/{l['code']}/README.md"; bl = lang_blocks[l['code']]
        cav = CAVEAT[l['reference']] + ('\n\n' + CAVEAT_CSG if l['code'] == 'csg' else '')
        banner('it-'+l['code'], f"Itinerario: {l['name']}", f"{l['family']} · {l['script']} · {sum(b['count'] for b in lang_blocks[l['code']])} clases planificadas"); s = header(f, f"Itinerario: {l['name']}", f"assets/docs/it-{l['code']}.svg")
        s += f"| Dato | Valor |\n|---|---|\n| Código | `{l['code']}` |\n| Familia | {l['family']} |\n| Escritura | {l['script']} |\n| Referencia de niveles | {l['reference']} |\n| Estado de la propuesta | {l['status']} |\n| Clases planificadas | {sum(b['count'] for b in bl)} |\n\n> [!NOTE]\n> {cav.replace(chr(10)+chr(10), chr(10)+'> ')}\n\n"
        s += "## Los seis bloques\n\n| Nivel | Bloque | Clases | Estado |\n|---|---|---:|---|\n"
        for i, b in enumerate(bl): s += f"| {i+1} · {LEVELS[i]} | [{b['id']}]({b['id']}/README.md) | {b['count']} | planificada |\n"
        _at = next((a for a in atlas if a['code'] == l['code']), {})
        if _at.get('fuentes_localizadas'):
            s += "\n## Referencias oficiales localizadas\n\n" + "\n".join(f"- [{FID[i]['titulo']}]({FID[i]['url']}) — {FID[i]['institucion']} (localizada {FID[i]['fecha_de_consulta']}; no leída por completo)" for i in _at['fuentes_localizadas']) + "\n"
        s += "\n> [!WARNING]\n> Los títulos de las clases de este itinerario siguen una **plantilla común** (p. ej. «sistema de escritura o señas»). Deben adaptarse a la realidad de la lengua en la fase de investigación, antes de desarrollar cualquier clase. Ver [Aprobación](../../docs/APROBACION.md).\n"
        s += footer(f)
        write(f, s)

# ---------------------------------------------------------------- navegación en fichas y bloques
NAV = re.compile(r'<!-- nav:inicio -->.*?<!-- nav:fin -->\n*', re.S)
def inject(path, nav, before=None):
    p = R/path; txt = p.read_text(); txt = NAV.sub('', txt)
    block = f"<!-- nav:inicio -->\n{nav}\n<!-- nav:fin -->\n"
    if before and before in txt: txt = txt.replace(before, block + '\n' + before, 1)
    else: txt = txt.rstrip('\n') + '\n\n' + block
    if p.read_text() != txt: p.write_text(txt)

def navigation():
    for b in blocks:
        rs = by_block[b['id']]
        for i, r in enumerate(rs):
            prev = f"[◀ {rs[i-1]['number']:03} — {rs[i-1]['title']}]({rs[i-1]['number']:03}.md)" if i else "◀ inicio del bloque"
            nxt = f"[{rs[i+1]['number']:03} — {rs[i+1]['title']} ▶]({rs[i+1]['number']:03}.md)" if i < len(rs)-1 else "fin del bloque ▶"
            inject(f"curriculum/{b['track']}/{b['id']}/{r['number']:03}.md", f"{prev} · [📘 Bloque](README.md) · {nxt}", before='[Volver al bloque](README.md)')
    for tr in ['core'] + [l['code'] for l in langs]:
        bl = [b for b in blocks if b['track'] == tr]
        for i, b in enumerate(bl):
            up = '[🌐 Itinerario](../README.md)' if tr != 'core' else '[📋 Índice](../../INDEX.md)'
            prev = f"[◀ {bl[i-1]['id']}](../{bl[i-1]['id']}/README.md)" if i else '◀ primer bloque'
            nxt = f"[{bl[i+1]['id']} ▶](../{bl[i+1]['id']}/README.md)" if i < len(bl)-1 else 'último bloque ▶'
            inject(f"curriculum/{tr}/{b['id']}/README.md", f"{prev} · {up} · {nxt}")

# ---------------------------------------------------------------- RUTAS
def bl_(i, text=None):
    b = next(x for x in blocks if x['id'] == i)
    return f"[{text or i}]({'../curriculum/'+b['track']+'/'+i+'/README.md'})"
def fi(i):
    r = next(x for x in rows if x['id'] == i)
    return f"[`{i}` {r['title']}](../curriculum/{r['track']}/{r['block']}/{r['number']:03}.md)"
def rutas_doc():
    cores = ', '.join(bl_(b['id']) for b in core)
    lingu = [
     ('Principiante absoluto', 'Quien no ha estudiado ninguna lengua extranjera o parte de cero en una nueva.',
      f"{bl_('core-01')} → {bl_('core-02')} → `<lengua>-01` → `<lengua>-02` → {bl_('core-05')} (conversación)",
      'Fundamentos → itinerario escogido, inicio y básico → conversación.'),
     ('Inglés para TI', 'Profesionales de tecnología que necesitan inglés de trabajo.',
      f"{bl_('en-01')} a {bl_('en-06')} + {fi('core-10-003')}, {fi('core-10-001')}, {fi('core-10-002')}, {fi('core-10-005')}, {fi('core-04-008')}",
      'en-01 a en-06, vocabulario, documentación, reuniones, entrevistas y presentaciones.'),
     ('Políglota', 'Quien estudia varias lenguas y quiere sostenerlas.',
      f"{bl_('core-01')}, {bl_('core-02')}, {bl_('core-03')} → lengua principal + segunda → {fi('core-03-010')} → {fi('core-10-010')}",
      'Adquisición → fonética y tipología → lengua principal + segunda → comparación → mantenimiento.'),
     ('Lingüista', 'Quien estudia el lenguaje como objeto científico.',
      f"Núcleo completo: {cores}",
      'Núcleo completo → corpus, métodos y proyecto de investigación.'),
     ('Traducción e interpretación', 'Quien media entre lenguas profesionalmente.',
      f"Dos itinerarios hasta `-05` y `-06` + {fi('core-05-009')}, {fi('core-08-011')}, {fi('core-04-008')}, {fi('core-09-008')}, {fi('core-10-009')}",
      'Dos itinerarios avanzados → mediación, terminología, calidad y ética.'),
     ('Docente', 'Quien enseña lenguas.',
      f"{bl_('core-01')}, {fi('core-08-001')}, {fi('core-08-002')}, {fi('core-08-003')}, {fi('core-08-012')}, {bl_('core-09')}",
      'Adquisición, diseño curricular, evaluación, accesibilidad y práctica supervisada (la práctica supervisada requiere formadores reales; no es parte del catálogo).'),
     ('Investigación', 'Quien investiga lenguaje o aprendizaje.',
      f"{bl_('core-08')}, {fi('core-10-006')}, {fi('core-10-007')}, {bl_('core-07')}",
      'Escritura académica, corpus, metodología reproducible y estudio de diversidad.'),
     ('Patrimonio lingüístico', 'Personas vinculadas a lenguas indígenas, con participación comunitaria.',
      f"{bl_('arn-01')}…, {bl_('ay-01')}…, {bl_('qu-01')}…, {bl_('rap-01')}… + {fi('core-07-007')}, {fi('core-07-008')}, {fi('core-07-010')}, {fi('core-09-010')}",
      'Itinerarios indígenas con participación comunitaria.'),
     ('Lengua de señas', 'Aprendizaje visogestual de la Lengua de Señas Chilena.',
      f"{bl_('csg-01')} a {bl_('csg-06')} + {fi('core-08-012')}",
      'Ruta visogestual con referentes competentes.'),
     ('Profesional internacional', 'Quien trabaja entre culturas.',
      f"{fi('core-10-001')}, {fi('core-10-004')}, {fi('core-10-005')}, {fi('core-05-005')}, {fi('core-05-006')}, {fi('core-05-010')} + itinerario(s) escogido(s)",
      'Negociación, redacción, reuniones y comunicación intercultural.'),
    ]
    s = "Una **ruta** es una selección ordenada de bloques y clases según un objetivo. No agrega contenido: reordena el catálogo. Todas son **propuestas por validar**; `<lengua>` se reemplaza por el código del itinerario (`en`, `ja`, `csg`…).\n\n"
    s += "| Ruta | Para quién | Recorrido (bloques y clases) |\n|---|---|---|\n"
    for nm, quien, rec, _ in lingu: s += f"| **{nm}** | {quien} | {rec} |\n"
    s += "\n## Definición original de cada ruta\n\nSe conserva la formulación inicial del programa.\n\n"
    for nm, _, _, orig in lingu: s += f"- **{nm}:** {orig}\n"
    s += "\n## Cómo elegir\n\n```mermaid\nflowchart TD\n    A{¿Qué quieres?} --> B[Aprender una lengua] --> B1[Principiante absoluto]\n    A --> C[Trabajar con una lengua] --> C1[Inglés TI · Traducción · Profesional internacional]\n    A --> D[Estudiar el lenguaje] --> D1[Lingüista · Investigación · Políglota]\n    A --> E[Enseñar] --> E1[Docente]\n    A --> F[Preservar lenguas] --> F1[Patrimonio · Lengua de señas]\n```\n"
    s += "\n> Las rutas dependen de clases que **aún no están desarrolladas**. Hoy sirven para planificar, no para estudiar."
    return s

# ---------------------------------------------------------------- DOCS
def docs():
    p_all = 'docs/'
    doc('docs/EMPIEZA-AQUI.md', 'Empieza aquí', f"""
## Primero, lo importante

Este repositorio contiene el **plan** de un programa de lenguas y lingüística, no el curso terminado. Hoy puedes **explorar la estructura** y **ayudar a revisarla**; todavía no puedes estudiar una clase. Detalle en [Estados](ESTADOS.md).

## En cinco pasos

1. Lee [qué es real y qué es plan](ESTADOS.md).
2. Mira [cómo está armado y cómo funciona](COMO-FUNCIONA.md).
3. Explora el [índice de clases](../curriculum/INDEX.md) o el [visor en línea]({PAGES}).
4. Elige una [ruta](RUTAS.md) para ver qué recorrido te corresponde.
5. Si vas a revisar: [Aprobación](APROBACION.md).

## Según quién eres

| Si… | Comienza por |
|---|---|
| Quieres aprender una lengua | La [ruta principiante](RUTAS.md) y el [itinerario](../curriculum/INDEX.md) de tu lengua |
| Eres hablante de una lengua del programa | [Ética y comunidades](ETICA-Y-COMUNIDADES.md): tu revisión es necesaria |
| Eres lingüista o docente | [Estándar pedagógico](ESTANDAR-PEDAGOGICO.md) y [Estructura de una clase](ESTRUCTURA-DE-CLASE.md) |
| Quieres aportar | [Contribuir](../CONTRIBUTING.md) |
| Evalúas el proyecto | [Aprobación](APROBACION.md) |
""", 'assets/estructura.svg')

    doc('docs/COMO-FUNCIONA.md', 'Cómo funciona', f"""
Esta página responde, sin ambigüedad: **cómo se arma el programa**, **cómo se procesa una clase** y **cómo se produce y se publica**.

## 1. Cómo se arma

![Estructura](../assets/estructura.svg)

- El programa tiene **{len(core)} bloques de núcleo común** y **{N_LANGS} itinerarios de lengua**, cada uno con **6 bloques** ({LEVELS[0]}, {LEVELS[1]}, {LEVELS[2]}, {LEVELS[3]}, {LEVELS[4]}, {LEVELS[5]}).
- Cada bloque tiene una **guía** y una lista de **clases** numeradas desde 001 dentro del bloque. La cantidad varía según la dificultad (entre 8 y 14 clases por bloque hoy).
- Cada clase tiene un ID estable: `<bloque>-<número>`, por ejemplo `ja-03-007`.
- El **catálogo** (`catalog/`) es la fuente única de verdad. README, índices, navegación y SVG se **generan** de él con `scripts/build_docs.py`, y el validador comprueba que todo esté sincronizado.

![Niveles](../assets/niveles.svg)

Los nombres de nivel son una propuesta orientativa. Para lenguas con referencia MCER la relación es aproximada; para el resto, la progresión es propia de la lengua. Nada equivale a una certificación oficial.

## 2. Cómo se procesa una clase (cuando exista)

![Ciclo](../assets/flujo-clase.svg)

| Paso | Qué hace la persona | Qué contiene la clase | Cómo se comprueba |
|---|---|---|---|
| 1 Preparar | Lee objetivo y prerrequisitos | Objetivo, prerrequisitos, vocabulario previo | Autodiagnóstico breve |
| 2 Recibir | Lee o escucha la explicación | Explicación, audio o video **con transcripción y velocidad** | Preguntas de comprensión |
| 3 Ver ejemplos | Sigue ejemplos graduados | Ejemplos originales de menor a mayor dificultad | Comparación con la explicación |
| 4 Practicar | Resuelve ejercicios | Al menos 5 **ejercicios resueltos** con criterios | Compara con la solución |
| 5 Producir | Habla, señala o escribe | Práctica autónoma con rúbrica | Autoevaluación o revisión de otra persona |
| 6 Evaluar | Rinde la evaluación por destreza | Comprensión, producción, interacción y mediación según la lengua | Criterios explícitos |
| 7 Repasar | Programa repasos | Tarjetas y portafolio | Calendario de repaso (SRS) |

Qué va en cada sección y cómo se escribe: [Estructura de una clase](ESTRUCTURA-DE-CLASE.md). La **guía del bloque** (≥ 5.000 palabras, sin repetir las clases) abre cada bloque y explica el recorrido completo.

## 3. Cómo se produce y se publica

![Estados](../assets/estados.svg)

```mermaid
flowchart LR
    A[1 Aprobar el programa] --> B[2 Lote piloto]
    B --> C[3 Investigar la lengua]
    C --> D[4 Redactar borrador]
    D --> E[5 Revisión de hablantes y lingüistas]
    E --> F[6 Validadores y revisión visual]
    F --> G[7 Publicar y registrar]
```

El programa define [12 estados](ESTADOS.md); este resumen agrupa el ciclo en cuatro etapas.

| Etapa | Condición para entrar | Quién lo decide |
|---|---|---|
| planificada | Existe la ficha con título y resultado esperado | Catálogo |
| en investigación / en desarrollo | Se reúnen fuentes y se redacta | Autoría |
| borrador | Hay contenido escrito que cumple la estructura | Autoría |
| revisada | Hablantes y especialistas la revisaron y se declararon las incertidumbres | Revisión externa |
| publicada | Pasa el estándar, los validadores y la revisión visual | Validadores + responsables |

Reglas: se avanza por **lotes** pequeños; cada lote deja un avance **verificable** y un **registro de pendientes**; nunca se declara un curso íntegro sin haberlo desarrollado y validado; no se inventan fuentes, pronunciaciones, traducciones ni equivalencias.

## 4. Qué es real hoy

Ver [Estados](ESTADOS.md) y [Herramientas](HERRAMIENTAS.md). Resumen: catálogo, fichas, navegación, visor y validador existen; clases, audio y herramientas de estudio, no.
""", 'assets/flujo-clase.svg')

    doc('docs/ESTRUCTURA-DE-CLASE.md', 'Estructura de una clase', f"""
Esta es la plantilla que debe cumplir toda clase **desarrollada**. Se deriva del [estándar pedagógico](ESTANDAR-PEDAGOGICO.md). Hoy ninguna clase la cumple: son fichas.

![Ciclo](../assets/flujo-clase.svg)

## Los 40 elementos (cuando correspondan a la lengua y al tema)

No se añaden secciones artificiales: cada elemento aparece **si el tema lo requiere**.

| Grupo | Elementos |
|---|---|
| Ubicación (1–5) | 1 Identificación · 2 Título · 3 Ubicación dentro del bloque · 4 Nivel · 5 Prerrequisitos |
| Intención (6–9) | 6 Objetivos · 7 Motivación · 8 Introducción · 9 Contexto histórico |
| Explicación (10–14) | 10 Definiciones simples · 11 Definiciones formales · 12 Fundamentos · 13 Explicaciones progresivas · 14 Terminología especializada |
| Ejemplos (15–19) | 15 Básicos · 16 Intermedios · 17 Avanzados · 18 De aplicación real · 19 Comparaciones |
| Recursos (20–23) | 20 Diagramas (≥ 3 recursos visuales cuando es natural) · 21 Tablas · 22 Representaciones fonéticas · 23 Audio o video |
| Corrección y práctica (24–30) | 24 Errores frecuentes · 25 Estrategias de corrección · 26 Actividades · 27 Ejercicios resueltos (≥ 5, paso a paso) · 28 Ejercicios propuestos · 29 Soluciones explicadas · 30 Casos de estudio |
| Evaluación (31–32) | 31 Formativa · 32 De competencias |
| Cierre (33–36) | 33 Glosario · 34 Conclusiones · 35 Bibliografía · 36 Fuentes verificadas |
| Conexiones (37–40) | 37 Clases anteriores · 38 Clases posteriores · 39 Aplicaciones profesionales · 40 Recursos para profundizar |

La extensión de **5.000 palabras sustantivas** cuenta solo contenido educativo: no metadatos, índices, referencias ni relleno.

## Reglas

- No inventar pronunciaciones, fuentes, traducciones ni equivalencias.
- Distinguir lo verificado de lo supuesto.
- La pronunciación y los dialectos se registran con fuente y variedad.
- Lenguas indígenas: contenido con participación y consentimiento comunitarios.
- Lenguas de señas: recursos visogestuales; la escritura no sustituye a las señas.
- Evaluar sin patologizar acentos ni diversidad lingüística.

## Plantillas

- [Plantilla de clase](plantillas/PLANTILLA-CLASE.md)
- [Plantilla de guía de bloque](plantillas/PLANTILLA-GUIA-BLOQUE.md)
""", 'assets/flujo-clase.svg')

    write('docs/plantillas/PLANTILLA-CLASE.md', "# [Título de la clase]\n\nID: `<bloque>-<NNN>` · Estado: en desarrollo · Versión: 0.0.0 · Autoría: … · Revisión: pendiente\n\n" + "\n".join(f"## {i}. {t}" for i, t in enumerate(['Identificación y ubicación (bloque, nivel)', 'Prerrequisitos y objetivos', 'Motivación e introducción', 'Contexto histórico (si corresponde)', 'Definiciones simples y formales', 'Fundamentos y explicaciones progresivas', 'Terminología especializada', 'Ejemplos básicos, intermedios, avanzados y de aplicación real', 'Comparaciones', 'Diagramas, tablas y representaciones fonéticas', 'Audio o video (fuente, licencia, transcripción, velocidad)', 'Errores frecuentes y estrategias de corrección', 'Actividades', 'Ejercicios resueltos (≥ 5, paso a paso)', 'Ejercicios propuestos y soluciones explicadas', 'Casos de estudio', 'Evaluación formativa y de competencias', 'Glosario', 'Conclusiones', 'Bibliografía y fuentes verificadas', 'Conexión con clases anteriores y posteriores', 'Aplicaciones profesionales y recursos para profundizar', 'Incertidumbres declaradas'], 1)) + "\n")
    write('docs/plantillas/PLANTILLA-GUIA-BLOQUE.md', "# [Título del bloque]\n\nCódigo: `<bloque>` · Estado: en desarrollo · Revisión: pendiente\n\nExtensión mínima: 5.000 palabras útiles, sin repetir el contenido de las clases.\n\n" + "\n".join(f"## {i}. {t}" for i, t in enumerate(['Introducción', 'Descripción', 'Motivación', 'Objetivos', 'Competencias', 'Prerrequisitos', 'Mapa de conocimientos', 'Clases', 'Recursos educativos', 'Actividades integradoras', 'Evaluaciones', 'Proyecto práctico', 'Glosario', 'Bibliografía', 'Relaciones con otros bloques', 'Rutas profesionales asociadas'], 1)) + "\n")

    ST12 = [('planificada', 'Ficha con título y resultado esperado; **no es una clase**', N_ROWS), ('en investigación', 'Se reúnen y verifican fuentes y datos de la lengua', 0), ('en desarrollo', 'Se redacta el contenido', 0), ('borrador', 'Contenido completo según la estructura, sin revisión externa', 0), ('pendiente de revisión', 'Entregada a revisores; sin dictamen', 0), ('revisada técnicamente', 'Formato, enlaces, licencias, accesibilidad y validadores', 0), ('revisada lingüísticamente', 'Hablantes y lingüistas; incertidumbres declaradas', 0), ('revisada pedagógicamente', 'Docentes: progresión, ejercicios, evaluación', 0), ('validada', 'Las tres revisiones aprobadas', 0), ('completa', 'Cumple toda la estructura y el estándar de extensión', 0), ('publicada', 'Disponible en el visor y en la documentación', 0), ('requiere actualización', 'Publicada con fuentes, normas o contenido por renovar', 0)]
    tabla12 = '\n'.join(f'| {i+1} | {a} | {b} | {c} |' for i, (a, b, c) in enumerate(ST12))
    doc('docs/ESTADOS.md', 'Estados: qué es real y qué es plan', f"""
![Estados](../assets/estados.svg)

## Los 12 estados de una clase

| # | Estado | Significado | Clases hoy |
|---:|---|---|---:|
{tabla12}

El diagrama resume el ciclo en cuatro etapas: **planificada → borrador → revisada → publicada**. «Revisada» agrupa los tres estados de revisión (técnica, lingüística y pedagógica) y «publicada» exige además estar *validada* y *completa*.

## Estados de una lengua

| Registro | Significado | Lenguas hoy |
|---|---|---:|
| Itinerario desarrollado | Sus clases están desarrolladas y revisadas | 0 |
| Itinerario planificado | Tiene bloques y fichas en el catálogo | {N_LANGS} |
| Solo atlas | Registrada sin itinerario ni datos verificados ([Atlas](ATLAS.md)) | {N_ATLAS_LANG} (+ {N_ATLAS_GRP} grupos) |

## Estados de los componentes

| Componente | Estado |
|---|---|
| Catálogo, fichas y atlas (solo nombres) | Existe |
| Navegación anterior / siguiente | Existe |
| Visor offline (filtro de catálogo) | Existe |
| Validador y CI | Existe |
| Clases, guías de bloque, audio, ejercicios | **No existen** |
| Herramientas de estudio (lector, diccionario, SRS…) | **No existen** ([detalle](HERRAMIENTAS.md)) |
| Fuentes verificadas | **Ninguna** consultada |
| Revisión externa | **Pendiente** |

El catálogo trae las {n(N_ROWS)} fichas como `planificada`. Panel numérico completo: [STATUS](../STATUS.md).
""", 'assets/estados.svg')

    doc('docs/HERRAMIENTAS.md', 'Herramientas de estudio', """
Esta tabla declara **qué existe y qué no**. Ninguna herramienta marcada ❌ está implementada.

| Herramienta | Para qué serviría | Estado |
|---|---|---|
| Visor del catálogo (`index.html`) | Buscar y filtrar bloques y fichas, ver atlas, roles y certificaciones | ✅ Existe |
| Validador (`scripts/validate.py`) | Comprobar estructura, enlaces y cifras | ✅ Existe |
| Lector de clases | Leer clases y seguir la navegación | ❌ Planificada |
| Diccionario multilingüe offline | Consulta con licencias de datos claras | ❌ Planificada |
| SRS (repaso espaciado) | Tarjetas y calendario de repaso | ❌ Planificada |
| Corpus de ejemplo licenciado | Concordancias y ejemplos con procedencia | ❌ Planificada |
| Ejercicios autocorregibles | Práctica con corrección inmediata | ❌ Planificada |
| Portafolio y progreso exportable | Registro propio, exportable | ❌ Planificada |
| Audio segmentado y control de velocidad | Escucha frase a frase | ❌ Planificada |
| Evaluación por destreza | Rúbricas por comprensión, producción, interacción y mediación | ❌ Planificada |
| Tutor IA opcional | Retroalimentación, **opcional y con privacidad** | ❌ Planificada |

## Principios de diseño

- **Offline primero**: el estudio no debe depender de una conexión.
- **Privacidad**: el progreso y el portafolio quedan en el dispositivo; sin envío de datos sin consentimiento expreso. El tutor IA es opcional.
- **Licencias**: cada dato, audio y corpus lleva su licencia y procedencia.
- **Dependencias**: si se usan, se gestionan con `uv` (Python) y `pnpm` (JavaScript).
- **Honestidad**: una herramienta no se anuncia como implementada hasta que exista, tenga pruebas y esté documentada.
""")

    doc('docs/APROBACION.md', 'Aprobación del programa', f"""
**Estado: aprobado el 2026-12-28 por el propietario, con las condiciones de esta página.** Aprobar no escribe clases: el siguiente paso es investigar la lengua del piloto y adaptar sus títulos; las clases se redactan después, con revisión.

## Qué se pide aprobar

| # | Decisión | Propuesta actual | ¿Aprobada? |
|---|---|---|---|
| 1 | Lista de {N_LANGS} lenguas | [`languages.json`](../catalog/languages.json) | ✅ Aprobada como lista inicial, ampliable |
| 2 | Estructura: núcleo común + 6 bloques por lengua | {len(core)} + {N_LANGS}×6 = {N_BLOCKS} bloques | ✅ Aprobada |
| 3 | Cantidad de clases por bloque | {n(N_ROWS)} fichas ({N_CORE_ROWS} núcleo, {n(N_LANG_ROWS)} lenguas) | ✅ Aprobada, con la condición de adaptar los títulos de cada lengua en su investigación, sin cambiar IDs |
| 4 | Estándar pedagógico | 5.000 palabras por clase y guía, ≥ 5 ejercicios resueltos, audio con transcripción | ✅ Aprobado |
| 5 | Rutas | [10 rutas](RUTAS.md) | ✅ Aprobadas como borrador; los demás roles se completan después |
| 6 | Licencias | MIT para el código y CC BY-SA 4.0 para el contenido ([decisión D-002](DECISIONES.md)) | ✅ Decidida por el propietario |
| 7 | Ampliación del alcance | [{N_ATLAS_LANG} lenguas solo en atlas](ATLAS.md), los 32 roles del prompt y bloques faltantes ([cotejo](ALCANCE-AMPLIADO.md)) | ✅ Aprobado solo el **registro de nombres**; los [bloques nuevos](PROPUESTA-BLOQUES.md) se deciden tras el piloto |
| 8 | Lote piloto | `core-01` (9 clases) e itinerario de Inglés (`en`, 6 bloques) | ✅ Aprobado. Las lenguas indígenas y la lengua de señas no pueden ser piloto sin participación comunitaria previa |

## Dimensión del esfuerzo

A 5.000 palabras por clase, {n(N_ROWS)} clases suman unas **{n(N_ROWS*5000)} palabras**, y las {N_BLOCKS} guías de bloque agregan otras **{n(N_BLOCKS*5000)}**: unos **{n((N_ROWS+N_BLOCKS)*5000)}** en total, con revisión de hablantes por lengua. Por eso se avanza por lotes.

## Diferencias y límites conocidos (transparencia)

- **Prompt maestro ampliado:** el vigente pide más de lo catalogado ({N_ATLAS_LANG} lenguas adicionales, 12 estados, roles, certificaciones, agentes…). Ver [Alcance ampliado](ALCANCE-AMPLIADO.md).
- **Alcance previo no recuperado:** no se encontró el texto exacto de la propuesta anterior. Lista de lenguas, cifras y estructura son una **reconstrucción**. Si dispones de la propuesta original, debe cotejarse; las diferencias se reportarán y **no se borrará ninguna clase**.
- **Títulos con plantilla:** en los 33 itinerarios, los títulos de clase siguen una plantilla común y no reflejan aún la realidad de cada lengua (por ejemplo, «sistema de escritura o señas» aparece también en Inglés). Deben adaptarse por lengua en la investigación previa, **sin cambiar IDs**: si cambia el orden o el alcance se registra una migración.
- **Fuentes:** la lista de [fuentes candidatas](FUENTES.md) **no fue consultada**.
- **Revisión externa:** ninguna lengua fue revisada por hablantes. Las lenguas indígenas y la lengua de señas requieren participación comunitaria desde el inicio.
- **Lenguas añadidas o faltantes:** se añadirán cuando la evidencia lo justifique, con aprobación.

## Qué viene ahora

1. ✅ Lista de lenguas y estructura congeladas.
2. ✅ Lote piloto definido: `core-01` y `en`.
3. ⏳ Investigar el inglés (variedades, registros, fuentes) y **proponer** sus títulos nuevos para revisión, sin tocar el catálogo hasta que se aprueben.
4. ⏳ Definir el equipo de revisión del piloto (hablantes, lingüistas, docentes).
5. ⏳ Redactar, revisar, validar y publicar el piloto; solo entonces se escala a otras lenguas.

Hasta el paso 3 aprobado **no se redacta ninguna clase**.
""")

    doc('docs/ACCESIBILIDAD-Y-EDADES.md', 'Accesibilidad y edades', """
Principios de diseño que cada clase desarrollada deberá cumplir. Son criterios, no contenido ya existente.

## Por edad y trayectoria

| Grupo | Criterios de diseño |
|---|---|
| Infancia | Juego, canciones, rutinas cortas, mucho input oral y gestual; sin metalenguaje gramatical |
| Escolares | Proyectos, lectura guiada, vínculo con otras asignaturas |
| Adultos | Objetivos propios, contextos laborales y cotidianos, explicación explícita |
| Mayores | Ritmo flexible, tipografía y audio ajustables, énfasis en sentido y memoria funcional |
| Hablantes de herencia | Parten de la comprensión oral que ya tienen; refuerzo de escritura y registros formales |
| Autoaprendizaje | Rutas claras, autodiagnóstico y rúbricas de autoevaluación |

## Accesibilidad

| Necesidad | Medidas previstas |
|---|---|
| Visual | Texto alternativo en diagramas, audio descriptivo, contraste y tamaño ajustables |
| Auditiva y sorda | Transcripción de todo audio, subtítulos, alternativas visogestuales; lengua de señas como lengua, no como adaptación |
| Motriz | Práctica sin dependencia de velocidad o precisión del puntero |
| Dislexia y dificultades de lectura | Tipografías legibles, textos segmentados, apoyo auditivo |
| Neurodiversidad | Estructura predecible, instrucciones explícitas, tiempos flexibles |

## Principio de evaluación

Se evalúa la comunicación lograda, **sin patologizar el acento ni la diversidad lingüística**. La pronunciación se entrena sin eliminar la identidad de quien aprende ([`core-02-010`](../curriculum/core/core-02/010.md)).
""")

    doc('docs/ETICA-Y-COMUNIDADES.md', 'Ética, consentimiento y comunidades', """
## Compromisos

| Tema | Compromiso |
|---|---|
| Lenguas indígenas | Mapudungun, aimara, quechua y rapa nui se desarrollan con **participación y autoridad comunitaria**, consentimiento y grafemarios contextualizados |
| Lengua de señas | La Lengua de Señas Chilena se trabaja con **referentes sordos competentes** y recursos visogestuales |
| Grabaciones | Audio y video propios o autorizados, con consentimiento informado y licencia explícita |
| Documentación | Preservar lenguas exige consentimiento y respeto de la propiedad cultural |
| Fuentes | Sin fuente verificable, el dato queda como pendiente; nunca se inventa |
| Validación | Hablantes y lingüistas revisan antes de publicar; las incertidumbres se declaran |
| Datos personales | Progreso y portafolio privados por defecto; tutor IA opcional |
| IA | Se declara su uso; los límites del ASR, TTS y traducción automática se enseñan ([`core-09`](../curriculum/core/core-09/README.md)) |

## Lo que todavía falta

Ninguna comunidad ni persona hablante ha revisado este programa. Hasta entonces, **ningún contenido en lenguas indígenas o de señas debe tratarse como validado**.
""")

    doc('docs/PREGUNTAS-FRECUENTES.md', 'Preguntas frecuentes', """
**¿Puedo estudiar ya una clase?** No. Las clases son fichas planificadas. Ver [Estados](ESTADOS.md).

**¿Qué diferencia hay entre ficha y clase?** La ficha tiene título y resultado esperado; la clase desarrollada cumple la [estructura completa](ESTRUCTURA-DE-CLASE.md).

**¿Es un programa de lenguajes de programación?** No. Trata de lenguas humanas y lingüística.

**¿Por qué cada bloque tiene distinta cantidad de clases?** Porque la dificultad varía por lengua y nivel; no hay numeración global.

**¿Qué significa `en-02-003`?** Clase 003 del bloque `en-02` (Inglés: Básico).

**¿Los niveles equivalen al MCER, HSK, JLPT o TOPIK?** No de forma oficial. Son orientativos y no se declaran equivalencias sin fuentes.

**¿Por qué los títulos de algunas lenguas parecen genéricos?** Porque siguen una plantilla que debe adaptarse por lengua antes de desarrollar. Ver [Aprobación](APROBACION.md).

**¿Qué pasó con la propuesta anterior?** No se recuperó su texto; la estructura actual es una reconstrucción por validar.

**¿Cuándo habrá clases?** Tras la aprobación, por lotes, empezando por un piloto. Ver [Hoja de ruta](../ROADMAP.md).

**¿Cómo ayudo?** Revisando como hablante o especialista: [Contribuir](../CONTRIBUTING.md).
""")

    doc('docs/RUTAS.md', 'Rutas profesionales y personales', rutas_doc())


    # --- Atlas
    def atl_table():
        out = ['| Lengua | Grupo del prompt maestro | Tipo | Registro |', '|---|---|---|---|']
        for a in ATLAS_ONLY: out.append(f"| {a['name']} | {a['group']} | {a['tipo']} | solo atlas |")
        return '\n'.join(out)
    doc('docs/ATLAS.md', 'Atlas lingüístico mundial', f"""
El atlas distingue tres registros, como exige el [prompt maestro](../PROMPT-MAESTRO.md):

| Registro | Significado | Cantidad hoy |
|---|---|---:|
| Itinerario desarrollado | Itinerario con clases desarrolladas y revisadas | 0 |
| Itinerario planificado | Los {N_LANGS} itinerarios del catálogo ([lista](../curriculum/INDEX.md)) | {N_LANGS} |
| Solo atlas | Lenguas mencionadas en el prompt maestro, **sin itinerario** | {N_ATLAS_LANG} (+ {N_ATLAS_GRP} grupos por especificar) |

> [!WARNING]
> El atlas contiene hoy **solo nombres y grupos**. Autodenominación, identificadores, familia, hablantes, vitalidad, escritura, recursos y mapas **no están cargados** y no se inventarán: cada dato exige fuente verificada (Glottolog, WALS, UNESCO, etc.). Los asteriscos del prompt («otras variedades», «otras lenguas originarias») se registran como *grupos por especificar*, no como lenguas.

Los datos están en [`catalog/atlas.json`](../catalog/atlas.json). Esta lista es ampliable y no tiene máximo.\n\n**Fuentes base previstas** (aún sin consultar): [Glottolog, WALS y Universal Dependencies](FUENTES.md), además de UNESCO para vitalidad. Se cargarán solo con licencia y atribución verificadas.

## Lenguas registradas solo en el atlas

{atl_table()}
""")

    # --- Alcance ampliado
    AL = [
     ('5, 13', 'Desarrollo del lenguaje infantil, alfabetización inicial, bilingüismo infantil y trastornos del lenguaje', 'Pendiente', 'Solo existe `core-01-009` (aprendizaje en infancia, adultez y vejez) y fichas generales de adquisición y bilingüismo. **No hay ninguna sobre desarrollo del lenguaje del niño**. Ver [Auditoría de contenido](AUDITORIA-DE-CONTENIDO.md) y [Análisis curricular](ANALISIS-CURRICULAR.md); propuesto como `inf-01` a `inf-08`.'),
     ('6-7', 'Catálogo de idiomas y atlas', 'Parcial', f'{N_LANGS} itinerarios + {ATXT} solo en el atlas, con nombre y grupo ([Atlas](ATLAS.md)). Faltan los campos del §7, mapas, árboles y líneas de tiempo.'),
     ('8', 'Niveles pre-A1 a C2 y especialización posterior', 'Parcial', '6 bloques por lengua con nombres propuestos; no hay bloque explícito pre-A1 ni de «especialización posterior» por idioma. La correspondencia con el MCER está por validar.'),
     ('9', 'Contenidos por idioma (pronunciación, gramática, léxico, comunicación, cultura)', 'Parcial', 'Los títulos por idioma siguen una plantilla genérica; hay que adaptarlos lengua por lengua.'),
     ('10', 'Lingüística general (más de 40 disciplinas)', 'Parcial', 'El núcleo tiene 99 fichas. Sin ficha propia: semiótica, gramática generativa, lingüística forense, lingüística clínica, onomástica, toponimia, filosofía del lenguaje, entre otras.'),
     ('11', 'Historia y evolución del lenguaje', 'Parcial', 'Cubiertos escrituras, cambio, contacto y lenguas en peligro. Sin ficha: origen del lenguaje, pidgins y criollas, colonialismo, lenguaje en Internet.'),
     ('12-13', 'Poliglotismo, neurociencia y psicología del aprendizaje', 'Parcial', 'Hay fichas de adquisición, memoria, práctica espaciada, transferencia y estrategias poliglotas. Sin ficha: cambio de código, intercomprensión, hiperpoliglotismo, ansiedad lingüística, neuromitos.'),
     ('14', 'Metodologías de enseñanza comparadas (23)', 'Pendiente', 'No hay bloque; propuesto como `core-11` en [Propuesta de bloques](PROPUESTA-BLOQUES.md).'),
     ('15', 'Comparación transversal por situación comunicativa', 'Parcial', 'Solo `core-03-010` Gramática comparada. Falta la dimensión transversal.'),
     ('16', 'Traducción e interpretación (bloques completos)', 'Parcial', 'Cuatro fichas sueltas (`core-05-009`, `core-08-011`, `core-09-008`, `core-10-009`). Faltan jurídica, médica, audiovisual, localización, CAT, posedición, entre otras.'),
     ('17', 'Idiomas aplicados a 38 profesiones', 'Pendiente', 'Solo existe `core-10` (10 fichas).'),
     ('18', 'Ruta integral de inglés para tecnología', 'Parcial', 'Ruta propuesta en [Rutas](RUTAS.md) con `en-01` a `en-06`; faltan clases específicas (Git, PR, code review, DevOps, papers…).'),
     ('19', 'Certificaciones lingüísticas (24)', 'Parcial', 'Lista de 24 en [Certificaciones](CERTIFICACIONES.md), sin datos verificados.'),
     ('20', 'IA y lenguaje', 'Parcial', 'Fichas `core-08-010`, `core-08-013` y `core-09`. Faltan tokenización, embeddings, RAG, sesgos, entre otras. Stanza, spaCy y su curso están como [herramientas candidatas](FUENTES.md).'),
     ('21', 'Herramientas y aplicaciones', 'Parcial', 'Solo el visor del catálogo (búsqueda, filtros, atlas, roles y certificaciones). Ver [Herramientas](HERRAMIENTAS.md).'),
     ('22', 'Datos, corpus y recursos', 'Pendiente', 'No existe arquitectura de corpus ni registro de procedencia y licencias.'),
     ('23', 'Estándar de clase de 40 elementos', 'Actualizado', 'La [estructura de clase](ESTRUCTURA-DE-CLASE.md) ya recoge los 40 elementos del prompt.'),
     ('24', 'Estándar de bloque de 16 elementos', 'Actualizado', 'La [plantilla de guía](plantillas/PLANTILLA-GUIA-BLOQUE.md) ya recoge los 16 elementos.'),
     ('25', 'Numeración independiente y tamaño variable', 'Cubierto', 'Cada bloque empieza en 001 y su tamaño varía. No hay migraciones registradas todavía.'),
     ('26', 'Glosarios (10 tipos)', 'Parcial', 'Solo el [glosario general](GLOSARIO.md) con 6 términos.'),
     ('27', 'Roles y rutas (32 roles, 14 campos cada una)', 'Parcial', f'10 rutas ([Rutas](RUTAS.md)) y los 32 roles registrados ([Roles](ROLES.md)); faltan los campos de competencias, proyectos, certificaciones, salidas y duración.'),
     ('28', 'Investigación científica', 'Parcial', 'Fichas `core-08` y `core-10-006/007`. Faltan tesis, revisión por pares, ciencia abierta, entre otras.'),
     ('29', 'Lenguas indígenas y preservación', 'Parcial', 'Itinerarios de 4 lenguas y fichas `core-07`. Kawésqar y yagán están solo en el atlas; falta un bloque de preservación.'),
     ('30', 'Arquitectura del repositorio', 'Parcial', 'Existen `catalog/`, `curriculum/`, `docs/`, `scripts/`, `assets/`. Las demás carpetas del prompt son orientativas y no se crean vacías (§32).'),
     ('31', 'Sistema agéntico (agentes, skills, harness)', 'Pendiente', 'No existen `agents/`, `skills/` ni `harness/`.'),
     ('32', 'Estados y registro de avance', 'Cubierto', '12 estados definidos ([Estados](ESTADOS.md)) y panel en [STATUS](../STATUS.md).'),
     ('33', 'Recursos visuales pedagógicos', 'Parcial', 'Hay 5 SVG de documentación; ninguno pedagógico de lengua.'),
     ('34', 'Formatos', 'Parcial', 'Existen Markdown, HTML, JSON, CSV y SVG. Faltan PDF, audio, notebooks y versión imprimible.'),
     ('35', 'Fuentes científicas', 'Pendiente', 'Lista de [fuentes candidatas](FUENTES.md) sin consultar; faltan ACL Anthology, ERIC, SciELO, Dialnet, OpenAlex, entre otras. Glottolog, WALS, UD, Stanza y spaCy figuran como [candidatas](FUENTES.md), sin consultar.'),
     ('36', 'Integración con otros programas', 'Pendiente', 'Sin referencias a otros programas; se enlazará solo tras verificarlos.'),
     ('37', 'Validaciones (23 comprobaciones)', 'Parcial', 'Hay 16 pruebas unitarias en `tests/` y el validador comprueba IDs, numeración, conteos, estados, navegación, cifras, SVG y enlaces internos. Sin validar: extensión real, prerrequisitos, glosarios, licencias, referencias externas, accesibilidad.'),
     ('38', 'Licencias', 'Cubierto', 'MIT para el código y CC BY-SA 4.0 para el contenido, según decisión del propietario ([Decisiones](DECISIONES.md), [auditoría](../LICENSING_AUDIT.md)). Los recursos de terceros conservan su licencia.'),
     ('39', 'Metodología de implementación', 'Cubierto', 'El prompt pide avanzar en contenidos. El propietario indicó expresamente **no desarrollar clases hasta aprobar el programa**. El programa ya fue aprobado (2026-12-28); la redacción comenzará con el piloto cuando se aprueben sus títulos.'),
     ('40', 'Versionado y registros', 'Cubierto', 'Existen `VERSION`, [CHANGELOG](../CHANGELOG.md), [ROADMAP](../ROADMAP.md), [STATUS](../STATUS.md) y [DECISIONES](DECISIONES.md).'),
    ]
    al_rows = '\n'.join(f'| §{a} | {b} | **{c}** | {d} |' for a, b, c, d in AL)
    doc('docs/ALCANCE-AMPLIADO.md', 'Alcance ampliado: cotejo con el prompt maestro', f"""
El [prompt maestro](../PROMPT-MAESTRO.md) vigente es más amplio que el catálogo reconstruido. Esta página compara cada sección con lo que existe. **No se borró nada**; las diferencias son trabajo pendiente o decisiones por tomar.

| Sección | Qué pide | Estado | Observación |
|---|---|---|---|
{al_rows}

## Resumen

| Estado | Secciones |
|---|---:|
| Cubierto | {sum(1 for a in AL if a[2]=='Cubierto')} |
| Actualizado en este lote | {sum(1 for a in AL if a[2]=='Actualizado')} |
| Parcial | {sum(1 for a in AL if a[2]=='Parcial')} |
| Pendiente | {sum(1 for a in AL if a[2]=='Pendiente')} |
| Divergencia por decidir | {sum(1 for a in AL if a[2]=='Divergencia')} |

## Cómo se incorporará lo que falta

Los bloques nuevos están propuestos en [Propuesta de bloques](PROPUESTA-BLOQUES.md). Sin renumerar ni borrar: nuevos bloques con IDs nuevos, migraciones explícitas cuando algo cambie de lugar y aprobación previa de la propietaria o el propietario. Las fichas del catálogo no se amplían con archivos vacíos (§32); lo faltante se propone en [Aprobación](APROBACION.md).
""")

    # --- Decisiones
    doc('docs/DECISIONES.md', 'Registro de decisiones', f"""
| ID | Fecha | Decisión | Origen | Estado |
|---|---|---|---|---|
| D-001 | 2026-12-28 | Repositorio público en GitHub, con `main` validado por CI | Propietario | Aplicada |
| D-002 | 2026-12-28 | Licencias: **MIT** para el código y **CC BY-SA 4.0** para el contenido (sustituye a la CC BY-SA provisional para todo) | Propietario | Aplicada |
| D-003 | 2026-12-28 | Publicación del visor con GitHub Pages | Propietario | Aplicada |
| D-004 | 2026-12-28 | No desarrollar clases hasta aprobar el programa | Propietario | Programa aprobado (D-009); aún no se redacta ninguna clase hasta aprobar los títulos del piloto |
| D-005 | 2026-12-28 | El prompt maestro ampliado reemplaza al resumido; el anterior queda en `docs/historico/` | Propietario | Aplicada |
| D-006 | 2026-12-28 | Doce estados de clase, según el prompt maestro | Prompt maestro | Aplicada |
| D-007 | 2026-12-28 | Atlas con tres registros: desarrollado, planificado y solo atlas | Prompt maestro | Aplicada (solo nombres) |
| D-009 | 2026-12-28 | Aprobado el programa: lista de 33 lenguas, estructura de 208 bloques, cantidades de clases (con adaptación de títulos), estándar pedagógico y 10 rutas como borrador | Propietario | Aplicada |
| D-010 | 2026-12-28 | Lote piloto: `core-01` e itinerario de Inglés (`en`); lenguas comunitarias y de señas excluidas hasta contar con participación comunitaria | Propietario | Aplicada |
| D-011 | 2026-12-28 | Del alcance ampliado se aprueba solo el registro de nombres en el atlas; los bloques nuevos se deciden tras el piloto | Propietario | Aplicada |
| D-012 | 2026-12-28 | La auditoría detecta que falta el desarrollo del lenguaje infantil; se proponen `inf-01` a `inf-07` y `vida-01` (sin crear) | Asistente, por indicación del propietario | **Pendiente de aprobación** |
| D-013 | 2026-12-28 | Registro de 20 fuentes curriculares y científicas (localizadas, no verificadas) y bloque propuesto `inf-08` | Asistente, por indicación del propietario | Aplicada; bloques pendientes de aprobación |
| D-008 | 2026-12-28 | Documentación y navegación generadas desde `catalog/` con `scripts/build_docs.py` | Asistente | Aplicada |
""")


    # --- Roles
    rr = '\n'.join(f"| {i+1} | {x['rol']} | {x['ruta_actual'] or '—'} | {x['estado']} |" for i, x in enumerate(roles))
    n_def = sum(1 for x in roles if x['ruta_actual'])
    doc('docs/ROLES.md', 'Roles de aprendizaje', f"""
El prompt maestro lista **{len(roles)} roles**. Hoy {n_def} se relacionan con una de las [10 rutas](RUTAS.md) y {len(roles)-n_def} no tienen ruta. Datos en [`catalog/roles.json`](../catalog/roles.json).

| # | Rol | Ruta actual | Estado |
|---:|---|---|---|
{rr}

## Roles sugeridos por la auditoría (no están en el prompt)

La [auditoría de contenido](AUDITORIA-DE-CONTENIDO.md) sugiere sumar, para la parte de infancia: **educador o educadora de párvulos**, **docente de lenguaje y comunicación**, **madre, padre o cuidador** y **persona que deriva y acompaña** (porque el programa no diagnostica). Se registran aquí y no en `catalog/roles.json` hasta ser aprobados.

## Campos que cada rol debe completar

Descripción · objetivo · perfil · competencias · prerrequisitos · bloques obligatorios · clases obligatorias · clases complementarias · proyectos · evaluaciones · certificaciones pertinentes · salidas profesionales · duración estimada · evidencias de aprendizaje.

Hoy **ningún rol tiene estos campos completos**: las rutas existentes solo indican bloques y clases del catálogo.

> [!IMPORTANT]
> Una ruta educativa **no habilita** para ejercer profesiones reguladas (traducción o interpretación jurídica, por ejemplo). Eso depende de requisitos legales ajenos al programa.
""")

    # --- Certificaciones
    cr = '\n'.join(f"| {x['nombre']} | {x['idioma']} | {x['estado']} |" for x in certs)
    doc('docs/CERTIFICACIONES.md', 'Certificaciones lingüísticas', f"""
Lista de las {len(certs)} certificaciones que menciona el prompt maestro. Datos en [`catalog/certificaciones.json`](../catalog/certificaciones.json).

> [!WARNING]
> **Ningún dato fue verificado.** Institución, niveles, estructura, duración, costos, vigencia, reconocimiento, centros y disponibilidad en Chile quedan vacíos hasta consultar la fuente oficial vigente, con fecha. Tampoco se declaran equivalencias entre certificaciones, ni se copian instrumentos de examen protegidos.

| Certificación | Idioma | Estado |
|---|---|---|
{cr}

## Qué se documentará por cada una

Institución responsable · objetivo · idioma · niveles · estructura · competencias evaluadas · duración · modalidades · requisitos · costos referenciales fechados · vigencia de resultados · reconocimiento · centros · disponibilidad en Chile · preparación recomendada · ejercicios y simulaciones **originales** · fuentes oficiales.
""")

    # --- Propuesta de bloques nuevos
    PB = [
     ('core-11', 'Metodologías de enseñanza de lenguas', '§14', 'Gramática-traducción, directo, audiolingual, comunicativo, tareas, proyectos, enfoque léxico, input, shadowing, dictogloss, loci, CLIL, IA y otras, con origen, evidencia y límites'),
     ('core-12', 'Lingüística general: disciplinas ampliadas', '§10', 'Semiótica, gramática funcional y generativa, lingüística cognitiva, textual, forense y clínica, onomástica, toponimia, etimología, geolingüística, filosofía del lenguaje'),
     ('core-13', 'Origen, historia y evolución del lenguaje', '§11', 'Hipótesis de origen, oralidad, escritura y sus sistemas, pidgins y criollas, colonialismo, globalización, lenguaje en Internet e IA'),
     ('core-14', 'Poliglotismo y multilingüismo', '§12', 'Bilingüismo a hiperpoliglotismo, cambio y mezcla de códigos, intercomprensión, mantenimiento, pérdida y recuperación, planes personales'),
     ('core-15', 'Neurociencia y psicología del aprendizaje', '§13', 'Memoria, atención, carga cognitiva, ansiedad lingüística, edad, dislexia, neuromitos frente a evidencia'),
     ('comp-01', 'Comparación interlingüística por situación comunicativa', '§15', 'Presentarse, pedir ayuda, negociar, explicar un problema técnico, entre otras, comparadas entre lenguas'),
     ('trad-01', 'Traducción: teoría y especialidades', '§16', 'Teoría, técnica, científica, jurídica, médica, financiera, audiovisual, literaria, subtitulado, doblaje'),
     ('trad-02', 'Interpretación y tecnologías de traducción', '§16', 'Consecutiva, simultánea, enlace, comunitaria, lengua de señas, memorias, CAT, traducción automática, posedición, calidad y ética'),
     ('trad-03', 'Localización e internacionalización de software', '§16', 'Localización, internacionalización y control de calidad'),
     ('prof-01', 'Idiomas aplicados a profesiones (serie)', '§17', 'Las 38 profesiones del prompt, agrupadas por familias; cada una con terminología, documentos, reuniones, entrevistas e informes'),
     ('ing-tec-01', 'Inglés profesional para tecnología', '§18', 'Documentación, Git y GitHub, pull requests, code review, DevOps, nube, ciberseguridad, IA, entrevistas, reuniones, currículum, LinkedIn, papers'),
     ('cert-01', 'Certificaciones y preparación', '§19', 'Descripción y preparación con ejercicios originales; sin equivalencias inventadas ni material protegido'),
     ('ia-01', 'Inteligencia artificial y lenguaje', '§20', 'PLN, tokenización, embeddings, modelos, ASR, TTS, RAG, evaluación, sesgos, alucinaciones, privacidad, preservación digital'),
     ('inv-01', 'Investigación lingüística: del pregrado al posdoctorado formativo', '§28', 'Método, diseño, corpus, anotación, estadística, reproducibilidad, escritura, revisión por pares, ciencia abierta, ética. Sin presentarse como título acreditado'),
     ('pres-01', 'Documentación y preservación de lenguas', '§29', 'Diversidad, revitalización, archivos, diccionarios comunitarios, derechos lingüísticos, con autoridad y consentimiento comunitario'),
     ('inf-01', 'Desarrollo del lenguaje en la infancia', '§5, §13', 'Comunicación prelingüística, gestos, primeras palabras, léxico y gramática tempranos, conversación, lenguaje y desarrollo cognitivo, social y emocional, juego, variación individual y cultural. Alineado con el núcleo Lenguaje Verbal de las bases de educación parvularia ([S-001](REGISTRO-DE-FUENTES.md)). Prioridad alta'),
     ('inf-02', 'Entorno lingüístico, familia y crianza', '§5, §13', 'Interacción adulto-niño, lectura compartida y narración, cuidadores y jardines infantiles, pantallas, desigualdad de acceso, lenguas de cuidado en comunidades. Prioridad alta'),
     ('inf-03', 'Alfabetización inicial y lectoescritura', '§5, §13', 'Concepto de lo impreso, conciencia fonológica, principio alfabético, lectura y escritura emergentes, transición a la escuela, dificultades de lectura y apoyos. Alineado con las bases y el programa de 1° básico ([S-004](REGISTRO-DE-FUENTES.md), [S-005](REGISTRO-DE-FUENTES.md)). Prioridad alta'),
     ('inf-04', 'Bilingüismo infantil y lenguas de herencia', '§5, §12', 'Crianza bilingüe, migración, escuela intercultural, hablantes de herencia, programas oficiales de lengua y cultura de pueblos originarios ([S-007](REGISTRO-DE-FUENTES.md), [S-008](REGISTRO-DE-FUENTES.md)), mitos frente a evidencia. Prioridad alta'),
     ('inf-05', 'Dificultades y trastornos del lenguaje en la infancia', '§13', 'Señales de alerta, diferencia entre variación y trastorno, trastorno del desarrollo del lenguaje (DLD) según el consenso CATALISE ([S-011](REGISTRO-DE-FUENTES.md)), habla y fluidez, audición, relación con otros diagnósticos, **cuándo y a quién derivar**. No diagnostica. Prioridad alta'),
     ('inf-06', 'Sordera infantil y lengua de señas: acceso temprano al lenguaje', '§6, §13', 'Adquisición de la lengua de señas, riesgos de privación lingüística, familias oyentes, decisiones informadas, comunidad sorda, marco legal chileno ([S-009](REGISTRO-DE-FUENTES.md)); con participación de personas sordas y contrastando posturas ([S-017](REGISTRO-DE-FUENTES.md) a [S-019](REGISTRO-DE-FUENTES.md)). Prioridad alta'),
     ('inf-07', 'Enseñar lenguas a niños y adolescentes', '§5, §14', 'Metodología por edad (preescolar, básica, media), juego, canciones, AICLE/CLIL, evaluación sin patologizar. Prioridad alta'),
     ('inf-08', 'Lenguaje y comunicación en la escuela (lengua materna)', '§5', 'Comunicación oral, lectura y escritura escolares; relación con los currículos oficiales de educación parvularia y básica; puente con la alfabetización inicial. Prioridad alta'),
     ('vida-01', 'Lenguaje, envejecimiento y recuperación', '§5, §13', 'Mantenimiento de idiomas en la vejez, afasia y deterioro del lenguaje, rehabilitación, apoyos y accesibilidad'),
     ('lex-01', 'Corpus, datos y recursos lingüísticos', '§22', 'Tipos de corpus, procedencia, licencias, consentimiento y calidad'),
    ]
    pb = '\n'.join(f"| `{a}` | {b} | {c} | {d} |" for a, b, c, d in PB)
    doc('docs/PROPUESTA-BLOQUES.md', 'Propuesta de bloques nuevos (sin crear)', f"""
Resuelve las brechas del [cotejo con el prompt maestro](ALCANCE-AMPLIADO.md). **Es una propuesta: no hay bloques ni fichas creadas.** Si se aprueba, cada bloque nacerá con ID nuevo, sin tocar los existentes.

| ID propuesto | Bloque | Sección del prompt | Contenido previsto |
|---|---|---|---|
{pb}

## Reglas al crearlos

- **Cantidad de clases variable:** se fija según complejidad y necesidad, no por simetría ([Cómo funciona](COMO-FUNCIONA.md)).
- Numeración desde 001 dentro de cada bloque, IDs estables y migraciones explícitas si algo cambia de lugar.
- Cada bloque entra al catálogo como `planificada`; no se crean archivos vacíos para aparentar avance.
- Los IDs son provisionales hasta la aprobación.

Lenguas adicionales: [Atlas](ATLAS.md). Roles y certificaciones: [Roles](ROLES.md), [Certificaciones](CERTIFICACIONES.md).
""")

    # --- Arquitectura
    doc('docs/ARQUITECTURA.md', 'Arquitectura del repositorio', f"""
## Qué existe hoy

| Ruta | Contenido | Generada |
|---|---|:-:|
| `catalog/` | Fuente de verdad: `blocks.json`, `curriculum.json`/`.csv`, `languages.json`, `atlas.json`, `roles.json`, `certificaciones.json` | No |
| `curriculum/` | Guías de bloque y fichas, con navegación | Parcial (la navegación) |
| `docs/` | Documentación, plantillas e histórico | Sí, casi toda |
| `assets/` | Diagramas SVG | Sí |
| `scripts/` | `build_docs.py` (genera) y `validate.py` (valida) | No |
| `tests/` | Pruebas unitarias del catálogo | No |
| `index.html` | Visor offline | Sí |
| `.github/workflows/` | CI: regenerar, comprobar sincronía, validar y probar | No |
| Raíz | README, STATUS, ROADMAP, CHANGELOG, CONTRIBUTING, PROMPT-MAESTRO, LICENSE (MIT), LICENSE-CONTENT.md (CC BY-SA 4.0), VERSION | Parcial |

## Flujo de datos

```mermaid
flowchart LR
    C[catalog/*.json] --> B[scripts/build_docs.py]
    B --> R[README, STATUS, docs/, assets/]
    B --> N[navegación en curriculum/]
    B --> V[index.html]
    C --> T[scripts/validate.py y tests/]
    R --> T
```

Se edita el catálogo o el generador, nunca las páginas derivadas. La CI falla si el resultado generado difiere de lo versionado.

## Carpetas del prompt maestro que aún no existen

El prompt propone `languages/`, `linguistics/`, `corpora/`, `audio/`, `exercises/`, `agents/`, `skills/`, `harness/`, `website/` y otras. Son **orientativas** y se crearán solo cuando tengan contenido real, para no aparentar avance. Detalle: [Alcance ampliado](ALCANCE-AMPLIADO.md).
""")


    # ================= documentos de gobierno, guías y comunidad (paridad con los otros programas)
    SUBS.update({})
    doc('docs/ALCANCE.md', 'Alcance', f"""
## Qué es el programa

Un currículo para estudiar **lenguas humanas** y **lingüística**, desde el nivel cero hasta el dominio, la especialización profesional y la investigación formativa.

## Qué incluye

| Dimensión | Alcance |
|---|---|
| Lenguas | {N_LANGS} itinerarios planificados; {N_ATLAS_LANG} lenguas más en el [atlas](ATLAS.md); ampliable sin máximo |
| Niveles | 6 bloques por lengua, adaptados a cada una; no se impone el MCER a todas |
| Destrezas | Comprensión, producción, interacción y mediación (en lenguas de señas, de forma visogestual) |
| Núcleo común | {len(core)} bloques de lingüística, aprendizaje, traducción, investigación y tecnología |
| Públicos | Infancia, escolares, adultos, mayores, personas con discapacidad, hablantes de herencia, profesionales |
| Salidas | Uso personal, profesional, docencia, traducción, investigación y preservación |

## Qué no es

- No es un curso de **lenguajes de programación**.
- No es una **certificación** ni prepara con material de examen protegido ([Certificaciones](CERTIFICACIONES.md)).
- No **habilita** para traducir o interpretar en contextos regulados.
- No sustituye a docentes, hablantes nativos ni evaluación profesional de trastornos del lenguaje.
- Las rutas de investigación **no son títulos** de pregrado, magíster, doctorado ni posdoctorado.

## Lo que hoy existe

La estructura, no el contenido: ver [Estados](ESTADOS.md) y [Alcance ampliado](ALCANCE-AMPLIADO.md).
""")

    doc('docs/GOBERNANZA.md', 'Gobernanza', f"""
## Responsable

El programa lo mantiene su autor, Vladimir Acuña, que decide qué se incorpora y cuándo se publica. **No hay comité académico ni revisores acreditados todavía**; la revisión de hablantes, lingüistas y comunidades está pendiente ([Ética y comunidades](ETICA-Y-COMUNIDADES.md)).

## Cómo se aprueba un cambio

1. Propuesta o issue con el problema y la fuente.
2. Cambio en `catalog/` o en `scripts/build_docs.py` (nunca en páginas generadas).
3. `python3 scripts/build_docs.py`, validador y pruebas en verde.
4. Revisión del mantenedor y fusión.

Los cambios de estructura (mover, dividir o unir bloques y clases) requieren **migración explícita** y no borran IDs.

## Compuerta de aprobación

El programa fue aprobado el 2026-12-28 ([Aprobación](APROBACION.md)). Aun así, **no se redacta ninguna clase** hasta que el propietario apruebe los títulos del piloto. Las decisiones se registran en [Decisiones](DECISIONES.md).

## Versiones

| Cambio | Número |
|---|---|
| Versión de desarrollo actual | {VERSION}, que se mantiene salvo indicación del propietario |
| Correcciones | 0.x.y |
| Un hito de la [hoja de ruta](../ROADMAP.md) | 0.x.0 |
| Contenido completo, revisado y publicado | 1.0.0 |
""")

    doc('docs/GUIA-DEL-ESTUDIANTE.md', 'Guía del estudiante', f"""
> [!NOTE]
> Describe cómo se estudiará **cuando existan clases desarrolladas**. Hoy solo hay fichas planificadas.

## Cómo estudiar una clase

| Momento | Qué haces |
|---|---|
| Antes | Lee objetivo y prerrequisitos; anota qué crees saber |
| Input | Lee o escucha con la transcripción; repite la escucha a distinta velocidad |
| Ejemplos | Sigue los ejemplos graduados sin saltar al más difícil |
| Práctica | Resuelve los ejercicios **antes** de abrir la solución explicada |
| Producción | Habla, señala o escribe; guarda la producción en tu portafolio |
| Cierre | Autoevalúa por destreza y programa el repaso |

## Cómo estudiar un bloque

1. Lee la guía del bloque.
2. Recorre las clases en orden; respeta los prerrequisitos.
3. Haz las actividades integradoras y el proyecto práctico.
4. Evalúa el bloque antes de pasar al siguiente.

## Si estudias varias lenguas

Mantén un ritmo sostenible, separa los contextos de práctica y consulta el bloque de poliglotismo ([propuesto](PROPUESTA-BLOQUES.md)). No presentes anécdotas de otras personas como evidencia.

## Autonomía

Usa el [autodiagnóstico y las rutas](RUTAS.md), registra tu progreso y repasa con espaciado. Si tienes una necesidad específica, revisa [Accesibilidad y edades](ACCESIBILIDAD-Y-EDADES.md).
""")

    doc('docs/GUIA-DEL-FORMADOR.md', 'Guía del formador', """
> [!NOTE]
> Orientación para docentes e instructores. Aún no hay clases para usar en el aula.

## Cómo usar el programa

| Tarea | Propuesta |
|---|---|
| Elegir el punto de partida | Ubicar a la persona por destreza, no por un solo nivel global |
| Secuenciar | Seguir el orden del bloque y sus prerrequisitos |
| Adaptar | Por edad y necesidades ([Accesibilidad y edades](ACCESIBILIDAD-Y-EDADES.md)) |
| Evaluar | Con criterios explícitos por destreza ([Competencias](COMPETENCIAS.md)) |
| Corregir | Priorizar la comunicación; no patologizar acentos ni variedades |
| Lenguas comunitarias o de señas | Trabajar con referentes de la comunidad ([Ética y comunidades](ETICA-Y-COMUNIDADES.md)) |

## Cuidados

- No presentar niveles del programa como equivalentes a certificaciones.
- Citar siempre las fuentes de los materiales que se agreguen.
- Reportar errores con el ID de la clase ([Contribuir](../CONTRIBUTING.md)).
""")

    doc('docs/METODOLOGIA.md', 'Metodología', """
## Principios

1. **No hay un único método universal:** se comparan enfoques y se elige según la lengua, el objetivo y la persona.
2. **Comprender y producir:** se combinan input comprensible, práctica de producción e interacción.
3. **Recuperar activamente y espaciar:** el repaso es parte de cada clase.
4. **Comparar lenguas:** cada lengua se enseña desde su propia estructura, no desde el modelo del inglés ni del español.
5. **Evidencia por encima de la anécdota:** se distingue lo investigado de los neuromitos y de las afirmaciones comerciales ([Estándares de evidencia](ESTANDARES-DE-EVIDENCIA.md)).
6. **Cultura y uso real:** pragmática, registro, variación y mediación desde el inicio.
7. **Accesibilidad y diversidad** como diseño, no como excepción.

## Enfoques que se estudiarán y compararán

Gramática-traducción, directo, audiolingual, comunicativo, basado en tareas y proyectos, léxico, input comprensible, inmersión, lectura extensiva e intensiva, shadowing, dictado y dictogloss, conversación, repetición espaciada, recuperación activa, loci, aprendizaje adaptativo, AICLE/CLIL y aprendizaje asistido por IA. Para cada uno se documentarán origen, fundamentos, procedimiento, ventajas, límites, evidencia y público: ver el bloque `core-11` en [Propuesta de bloques](PROPUESTA-BLOQUES.md).

Esta página enumera los enfoques; **aún no los desarrolla**.
""")

    doc('docs/COMPETENCIAS.md', 'Competencias', """
Marco de destrezas con el que se describirá y evaluará cada bloque. Los descriptores concretos **están por definir lengua por lengua**.

| Destreza | Qué describe | En lenguas de señas |
|---|---|---|
| Comprensión auditiva | Entender lo que se oye, en distintas variedades y velocidades | Comprensión de video signado |
| Comprensión lectora | Entender textos de distinto género | Lectura de glosas y textos solo como apoyo; no sustituye la lengua |
| Expresión oral | Hablar con claridad y adecuación | Producción signada |
| Expresión escrita | Escribir con corrección y registro | Escritura como lengua segunda y de apoyo |
| Interacción | Conversar y reparar la comunicación | Interacción visogestual con espacio signante y rasgos no manuales |
| Mediación | Facilitar la comprensión entre personas, textos o lenguas | Mediación y, en su caso, interpretación |
| Competencia intercultural | Entender y adecuarse a normas sociales y culturales | Cultura de la comunidad sorda |

## Reglas

- Las destrezas se evalúan por separado; una persona puede estar en niveles distintos.
- **No** se declaran equivalencias oficiales con MCER, HSK, JLPT, TOPIK u otros sin fuente oficial ([Fuentes](FUENTES.md)).
- Los descriptores se contrastarán con marcos pertinentes a cada lengua (por ejemplo, el volumen complementario del MCER para lenguas con referencia MCER), una vez verificado.
""")

    doc('docs/ESTANDARES-DE-EVIDENCIA.md', 'Estándares de evidencia', """
Cada afirmación sustantiva de una clase deberá llevar una etiqueta de evidencia.

| Etiqueta | Cuándo se usa |
|---|---|
| ✅ Verificada | Hay fuente consultada con autoría, edición, URL o DOI y fecha, y coincide con lo afirmado |
| 📚 Consenso | Ampliamente aceptada, con fuentes secundarias fiables |
| 🧪 Hipótesis | Propuesta en debate científico |
| ⚖️ Controvertida | Hay posiciones enfrentadas; se presentan ambas |
| 📣 Anecdótica | Testimonio o experiencia personal; **no es evidencia científica** |
| ⏳ Por verificar | Sin comprobar; no se cita como respaldo |

## Fuentes

Se distinguen **primarias, secundarias y divulgativas**. Para cada fuente se registra edición, autoría, URL, fecha de consulta, pertinencia y licencia. No se inventan autores, libros, papers ni DOI.

## Estado actual

**Ninguna fuente ha sido consultada.** La lista de [fuentes candidatas](FUENTES.md) es solo un punto de partida.
""")

    ml = '\n'.join(f"| [{l['name']}](../curriculum/{l['code']}/README.md) | {l['reference']} | {sum(b['count'] for b in lang_blocks[l['code']])} | 0 | 0 % |" for l in langs)
    mc = '\n'.join(f"| [{b['id']}](../curriculum/core/{b['id']}/README.md) | {b['title']} | {b['count']} | 0 | 0 % |" for b in core)
    doc('docs/MATRIZ-DE-COBERTURA.md', 'Matriz de cobertura', f"""
Generada desde el catálogo. «Desarrolladas» son clases con contenido educativo completo; hoy **ninguna**.

## Núcleo común

| Bloque | Tema | Planificadas | Desarrolladas | Avance |
|---|---|---:|---:|---:|
{mc}

## Itinerarios de lengua

| Lengua | Referencia | Planificadas | Desarrolladas | Avance |
|---|---|---:|---:|---:|
{ml}

Contenidos del prompt maestro sin cobertura todavía: [Alcance ampliado](ALCANCE-AMPLIADO.md).
""")

    doc('docs/PROGRAMA.md', 'Programa académico', f"""
Secuencia propuesta (por validar). Cada fase usa bloques del catálogo.

| Fase | Qué se estudia | Bloques |
|---|---|---|
| 1 · Fundamentos | Cómo se aprende y cómo suenan y se estructuran las lenguas | [core-01](../curriculum/core/core-01/README.md), [core-02](../curriculum/core/core-02/README.md), [core-03](../curriculum/core/core-03/README.md), [core-04](../curriculum/core/core-04/README.md) |
| 2 · Una lengua | Itinerario escogido, de Inicio a Intermedio | `<lengua>-01` a `<lengua>-03` |
| 3 · Comunicación y escritura | Discurso, escrituras y mediación | [core-05](../curriculum/core/core-05/README.md), [core-06](../curriculum/core/core-06/README.md) |
| 4 · Dominio | Itinerario de Intermedio avanzado a Dominio | `<lengua>-04` a `<lengua>-06` |
| 5 · Contexto y variación | Historia, contacto, sociolingüística | [core-07](../curriculum/core/core-07/README.md) |
| 6 · Aplicación e investigación | Tecnología, profesión, investigación | [core-08](../curriculum/core/core-08/README.md), [core-09](../curriculum/core/core-09/README.md), [core-10](../curriculum/core/core-10/README.md) |

Las lenguas adicionales se pueden estudiar en paralelo ([Rutas](RUTAS.md)). El detalle completo está en el [índice](../curriculum/INDEX.md).
""")

    doc('docs/SEGURIDAD-Y-LIMITES.md', 'Seguridad y límites', """
| Tema | Límite |
|---|---|
| Certificaciones | El programa **no certifica** ni garantiza resultados en exámenes |
| Traducción e interpretación | La competencia lingüística avanzada **no equivale** a acreditación para contextos regulados (jurídicos, sanitarios u oficiales) |
| Dificultades del lenguaje | Dislexia o trastornos del lenguaje requieren evaluación profesional; el programa no diagnostica |
| Desarrollo del lenguaje infantil | Ningún material del programa **reemplaza** el control de salud, la evaluación fonoaudiológica o la de audición. Ante una duda sobre el lenguaje de un niño o una niña, **consultar a un profesional** sin esperar; el programa no fija hitos ni plazos propios |
| Tecnología del habla | Las puntuaciones de reconocimiento de voz son orientativas, **no medidas infalibles** de dominio |
| IA | Puede equivocarse o inventar; el tutor IA es opcional y no sustituye a hablantes ni docentes |
| Datos personales | Grabaciones y progreso son privados por defecto; nada se envía sin consentimiento |
| Comunidades | No se publican traducciones ni materiales de lenguas indígenas o de señas sin validación y consentimiento comunitarios |
| Contenido de terceros | No se redistribuye material protegido |

Para problemas del repositorio: [Seguridad del repositorio](../SECURITY.md).
""")

    doc('docs/VALIDACION.md', 'Validación', f"""
## Qué se valida hoy

| Comprobación | Dónde |
|---|---|
| IDs únicos y coherentes con bloque y número | `validate.py`, `tests/` |
| Numeración independiente desde 001 y tamaño variable | `validate.py`, `tests/` |
| Estados válidos (12) y compuerta: todas planificadas | `validate.py`, `tests/` |
| Archivos de ficha, guía y navegación presentes | `validate.py`, `tests/` |
| Atlas, roles y certificaciones consistentes | `validate.py`, `tests/` |
| Cifras de la documentación sincronizadas con el catálogo | `validate.py`, CI |
| Documentación regenerada sin cambios | CI (`git diff --exit-code`) |
| Enlaces relativos y SVG existentes | `validate.py`, `tests/` |
| Visor con todas las clases | `tests/` |

```bash
python3 scripts/build_docs.py
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

## Qué todavía no se valida

Extensión real de clases y guías, prerrequisitos circulares, glosarios, licencias de recursos, referencias externas, accesibilidad del visor, compatibilidad entre sistemas y exportaciones. Se añadirán cuando existan los contenidos que verificar. Ninguna prueba se informa como aprobada si no se ejecutó.
""")

    doc('docs/README.md', 'Documentación', """
| Documento | Para qué sirve |
|---|---|
| [Empieza aquí](EMPIEZA-AQUI.md) | Primeros pasos según quién eres |
| [Cómo funciona](COMO-FUNCIONA.md) | Cómo se arma, procesa y publica |
| [Programa académico](PROGRAMA.md) | Secuencia de fases y bloques |
| [Alcance](ALCANCE.md) · [Alcance ampliado](ALCANCE-AMPLIADO.md) | Qué es y qué no es; cotejo con el prompt maestro |
| [Estructura de una clase](ESTRUCTURA-DE-CLASE.md) · [Estándar pedagógico](ESTANDAR-PEDAGOGICO.md) | Requisitos de cada clase |
| [Metodología](METODOLOGIA.md) · [Competencias](COMPETENCIAS.md) · [Estándares de evidencia](ESTANDARES-DE-EVIDENCIA.md) | Cómo se enseña, se evalúa y se respalda |
| [Guía del estudiante](GUIA-DEL-ESTUDIANTE.md) · [Guía del formador](GUIA-DEL-FORMADOR.md) | Para quien estudia y para quien enseña |
| [Estados](ESTADOS.md) · [Estado actual](ESTADO.md) · [Matriz de cobertura](MATRIZ-DE-COBERTURA.md) · [STATUS](../STATUS.md) | Qué es real y cuánto avanzó |
| [Herramientas](HERRAMIENTAS.md) | Qué existe y qué no |
| [Aprobación](APROBACION.md) · [Decisiones](DECISIONES.md) · [Gobernanza](GOBERNANZA.md) | Decisiones y responsables |
| [Atlas](ATLAS.md) · [Roles](ROLES.md) · [Certificaciones](CERTIFICACIONES.md) · [Rutas](RUTAS.md) | Lenguas, roles, certificaciones y recorridos |
| [Registro de fuentes](REGISTRO-DE-FUENTES.md) · [Análisis curricular](ANALISIS-CURRICULAR.md) | 20 fuentes localizadas y qué enseñan los currículos sobre lenguaje |
| [Auditoría de contenido](AUDITORIA-DE-CONTENIDO.md) · [Propuesta de bloques](PROPUESTA-BLOQUES.md) · [Arquitectura](ARQUITECTURA.md) | Qué falta (empezando por el lenguaje infantil) y cómo está armado el repositorio |
| [Accesibilidad y edades](ACCESIBILIDAD-Y-EDADES.md) · [Ética y comunidades](ETICA-Y-COMUNIDADES.md) · [Seguridad y límites](SEGURIDAD-Y-LIMITES.md) | Inclusión, consentimiento y límites |
| [Validación](VALIDACION.md) | Qué se comprueba y cómo |
| [Fuentes](FUENTES.md) · [Glosario](GLOSARIO.md) · [Preguntas frecuentes](PREGUNTAS-FRECUENTES.md) | Referencias y dudas |
| [Plantilla de clase](plantillas/PLANTILLA-CLASE.md) · [Plantilla de guía](plantillas/PLANTILLA-GUIA-BLOQUE.md) · [Prompt maestro](../PROMPT-MAESTRO.md) | Moldes y origen del proyecto |
| [Licencias](../LICENSING_AUDIT.md) · [Marcas](../TRADEMARKS.md) · [Avisos de terceros](../THIRD_PARTY_NOTICES.md) | Propiedad intelectual |
""")

    # ---------------- raíz: comunidad y licencias
    doc('INSTALL.md', 'Instalación y uso local', """
Para **leer** no hay que instalar nada: navega el repositorio en GitHub desde el [índice](curriculum/INDEX.md) o abre el [visor en línea](https://vladimiracunadev-create.github.io/integral-polyglot-and-linguistics-program/).

## Uso local

| Necesitas | Para |
|---|---|
| Un navegador moderno | Abrir `index.html` (funciona sin conexión) |
| Python 3.12 o superior, sin dependencias externas | Regenerar la documentación y validar |

```bash
git clone https://github.com/vladimiracunadev-create/integral-polyglot-and-linguistics-program.git
cd integral-polyglot-and-linguistics-program
python3 scripts/build_docs.py
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

Si en el futuro se agregan dependencias, se gestionarán con `uv` (Python) y `pnpm` (JavaScript).
""")
    doc('SUPPORT.md', 'Soporte', """
| Necesidad | Dónde |
|---|---|
| Dudas sobre el programa | [Preguntas frecuentes](docs/PREGUNTAS-FRECUENTES.md) |
| Problemas al validar o generar | [Instalación](INSTALL.md) |
| Errores de contenido o enlaces | Issue con el ID de la ficha y la frase |
| Proponer una lengua, bloque o ruta | Issue explicando el vacío y sus fuentes |
| Datos personales o vulnerabilidades | [Seguridad del repositorio](SECURITY.md) |
| Revisión de hablantes o comunidades | Issue indicando lengua y variedad |

Es un proyecto mantenido por una persona; no hay plazos de respuesta comprometidos.
""")
    doc('SECURITY.md', 'Seguridad del repositorio', """
## Qué reportar

- Vulnerabilidades en los scripts o en los flujos de CI.
- Datos personales, grabaciones o materiales de comunidades publicados sin consentimiento.
- Contenido que infrinja derechos de autor.

## Cómo reportar

Abre un issue **sin incluir datos sensibles** y, si es delicado, di solo que necesitas un canal privado; se acordará uno. No publiques detalles de una vulnerabilidad hasta que se corrija.

## Qué no cubre

Seguridad de sitios o servicios de terceros enlazados, ni la de las herramientas futuras que aún no existen. Ver [Seguridad y límites](docs/SEGURIDAD-Y-LIMITES.md).
""")
    doc('CODE_OF_CONDUCT.md', 'Código de conducta', """
Aplica a issues, pull requests y cualquier espacio del proyecto.

## Compromisos

- Trato respetuoso, sin acoso ni discriminación.
- **Respeto a la diversidad lingüística:** ninguna lengua, variedad o acento se trata como inferior.
- Respeto a las comunidades de hablantes y a su autoridad sobre sus lenguas.
- Críticas al contenido, no a las personas.
- Honestidad: no inventar fuentes, traducciones ni datos.

## Incumplimientos

Se pueden reportar por issue o por el canal de [Seguridad](SECURITY.md). El mantenedor puede editar, ocultar o rechazar contribuciones y limitar la participación.
""")
    write('CITATION.cff', f"""cff-version: 1.2.0
title: "Programa Integral de Poliglotismo y Lingüística"
message: "Si usas este material, cítalo así."
type: dataset
authors:
  - family-names: "Acuña"
    given-names: "Vladimir"
version: "{VERSION}"
date-released: "2026-12-28"
license: CC-BY-SA-4.0
repository-code: "https://github.com/{REPO}"
""")
    doc('DATA_LICENSES.md', 'Licencias de datos', f"""
| Datos | Origen | Licencia | Estado |
|---|---|---|---|
| `catalog/` (bloques, clases, lenguas, atlas, roles, certificaciones) | Elaboración propia | [CC BY-SA 4.0](LICENSE-CONTENT.md) | Decidida ([D-002](docs/DECISIONES.md)) |
| Nombres de lenguas del atlas | Los registra el prompt maestro; son nombres, sin datos de terceros | CC BY-SA 4.0 | Solo nombres |
| Corpus, diccionarios, listas de frecuencia, audio | **No incluidos** | — | — |

## Reglas para datos futuros

Registrar procedencia, licencia, autoría, idioma, variedad, fecha, revisión, restricciones, calidad y consentimiento. No asumir que lo disponible en Internet es redistribuible. Los datos de terceros (Glottolog, WALS, PHOIBLE, Universal Dependencies y otros) conservan su licencia y atribución.
""")
    doc('ASSET_LICENSES.md', 'Licencias de recursos gráficos', """
| Recurso | Origen | Licencia |
|---|---|---|
| SVG de `assets/` y `assets/docs/` | Generados por `scripts/build_docs.py` | [CC BY-SA 4.0](LICENSE-CONTENT.md) |
| Emojis | Los dibuja el sistema de quien lee | No se distribuyen |
| Insignias | Servidas por shields.io y GitHub | Condiciones de esos servicios |
| Audio, video, fuentes, fotografías | **No incluidos** | — |

Todo recurso futuro de terceros llevará su licencia y atribución en [Avisos de terceros](THIRD_PARTY_NOTICES.md).
""")
    doc('THIRD_PARTY_NOTICES.md', 'Avisos de terceros', """
Hoy el repositorio **no redistribuye materiales de terceros**: ni corpus, ni diccionarios, ni audio, ni textos de exámenes.

Cuando se incorporen, cada uno se listará aquí con autoría, fuente, licencia, atribución exigida y restricciones. El GitHub Pages y las insignias usan servicios de GitHub y shields.io bajo sus propias condiciones.
""")
    doc('TRADEMARKS.md', 'Marcas', """
Los nombres de exámenes, certificaciones, marcos, instituciones y productos que aparecen en el material (por ejemplo MCER, IELTS, TOEFL, DELE, DELF, HSK, JLPT, TOPIK, ACTFL) pertenecen a sus titulares. Se citan para estudiarlos y su mención **no implica afiliación, respaldo ni certificación**. El programa no reproduce instrumentos de examen protegidos.
""")
    doc('LICENSING_AUDIT.md', 'Auditoría de licencias', """
| Componente | Licencia vigente | Observación |
|---|---|---|
| Contenido, catálogo, documentación y diagramas | [CC BY-SA 4.0](LICENSE-CONTENT.md) | Decisión del propietario (D-002) |
| Código (`scripts/`, `tests/`, `index.html`, flujos de CI) | [MIT](LICENSE) | Decisión del propietario (D-002); el visor incluye el catálogo, que sigue siendo CC BY-SA |
| Recursos de terceros | — | No hay |
| Datos de comunidades | — | No hay; requieren consentimiento y licencia comunitaria |

Ver [Aprobación](docs/APROBACION.md), [Decisiones](docs/DECISIONES.md) y [Datos](DATA_LICENSES.md). **No se cambia ninguna licencia sin decisión del propietario.** Autoría: Vladimir Acuña.
""")
    # plantillas de GitHub
    write('.github/PULL_REQUEST_TEMPLATE.md', """## Qué cambia

## Checklist
- [ ] Edité `catalog/` o `scripts/build_docs.py`, no páginas generadas
- [ ] `python3 scripts/build_docs.py` sin diferencias pendientes
- [ ] `python3 scripts/validate.py` y `python3 -m unittest discover -s tests` en verde
- [ ] No inventé fuentes, pronunciaciones ni traducciones
- [ ] Respeté licencias, consentimiento y autoridad comunitaria
""")
    write('.github/ISSUE_TEMPLATE/error-de-contenido.md', """---
name: Error de contenido o enlace
about: Reportar un error en una ficha, documento o enlace
---

**ID de la ficha o documento:**

**Qué está mal:**

**Fuente que lo respalda (si existe):**
""")
    write('.github/ISSUE_TEMPLATE/propuesta.md', """---
name: Proponer lengua, bloque o ruta
about: Ampliar el programa
---

**Qué se propone:**

**Qué vacío cubre:**

**Fuentes verificables:**

**¿Requiere revisión de hablantes o comunidad?**
""")

    doc('docs/AUDITORIA-DE-CONTENIDO.md', 'Auditoría de contenido faltante', f"""
Revisión del catálogo para detectar temas que **deberían estar y no están**. El primer hallazgo es el más importante.

## Hallazgo prioritario: el lenguaje en el desarrollo infantil

El lenguaje es central en el desarrollo de una niña o un niño: se relaciona con el pensamiento, el aprendizaje escolar, la vida social y emocional y el acceso a la cultura. El catálogo **casi no lo trata**.

| Qué existe hoy | Qué falta |
|---|---|
| [`core-01-001`](../curriculum/core/core-01/001.md) Adquisición de L1 y L2 | Cómo se desarrolla el lenguaje en la infancia, etapa por etapa |
| [`core-01-009`](../curriculum/core/core-01/009.md) Aprendizaje en infancia, adultez y vejez | Una sola ficha para toda la vida; nada específico de la niñez |
| [`core-07-006`](../curriculum/core/core-07/006.md) Bilingüismo | Bilingüismo y lenguas de herencia en la infancia, crianza bilingüe |
| [`core-08-006`](../curriculum/core/core-08/006.md) Psicolingüística y [`core-08-007`](../curriculum/core/core-08/007.md) Neurolingüística | Aplicaciones al desarrollo temprano |
| Principio de «actividades por edad» en el [estándar](ESTANDAR-PEDAGOGICO.md) | No hay fichas de enseñanza de lenguas a niños, ni de alfabetización inicial |

Una búsqueda por palabras clave sobre los títulos del núcleo común no encontró ninguna ficha sobre bebés, niñez, lectoescritura, conciencia fonológica, dislexia, trastornos del lenguaje, sordera infantil, crianza, juego ni pantallas.

### Qué se propone (sin crear; esperan tu aprobación)

| ID | Bloque | Prioridad |
|---|---|---|
| `inf-01` | Desarrollo del lenguaje en la infancia | Alta |
| `inf-02` | Entorno lingüístico, familia y crianza | Alta |
| `inf-03` | Alfabetización inicial y lectoescritura | Alta |
| `inf-04` | Bilingüismo infantil y lenguas de herencia | Alta |
| `inf-05` | Dificultades y trastornos del lenguaje en la infancia (detección y derivación) | Alta |
| `inf-06` | Sordera infantil y lengua de señas: acceso temprano al lenguaje | Alta |
| `inf-07` | Enseñar lenguas a niños y adolescentes | Alta |
| `inf-08` | Lenguaje y comunicación en la escuela (lengua materna) | Alta |
| `vida-01` | Lenguaje, envejecimiento y recuperación | Media |

El detalle está en [Propuesta de bloques](PROPUESTA-BLOQUES.md). La cantidad de clases de cada bloque se fijará según su complejidad, no por simetría.

### Reglas propias de este tema

- **No se inventan hitos, edades ni plazos.** Las pautas de desarrollo se tomarán de fuentes oficiales vigentes y verificadas, con fecha, y se citarán.
- **No diagnostica ni reemplaza** control de salud, evaluación fonoaudiológica o de audición ([Seguridad y límites](SEGURIDAD-Y-LIMITES.md)).
- **Variación no es trastorno:** se distinguen diversidad lingüística, bilingüismo y dialecto de las dificultades que requieren apoyo; no se patologiza.
- **Sordera y lengua de señas:** se desarrollan con personas sordas y la comunidad ([Ética y comunidades](ETICA-Y-COMUNIDADES.md)); se explican los riesgos de privar de lenguaje a un niño o niña sin imponer una única decisión familiar.
- Cuidado de la lengua y la cultura de cada comunidad: no se presentan pautas de crianza de una cultura como universales.
- Material para familias en lenguaje claro y accesible.

### Qué aportó la investigación (2026-12-28)

Se buscaron currículos oficiales, programas escolares y literatura sobre desarrollo del lenguaje. Se **localizaron {len(fuentes)} fuentes**, registradas con enlace y fecha en el [Registro de fuentes](REGISTRO-DE-FUENTES.md), y se analizaron en el [Análisis curricular](ANALISIS-CURRICULAR.md). Importante: son documentos **localizados**, no leídos por completo ni verificados.

Hallazgos que cambian el programa:

1. **El lenguaje ya es un eje oficial del currículo chileno desde la sala cuna** (núcleo Lenguaje Verbal) y en básica se organiza en comunicación oral, lectura y escritura. Eso valida `inf-01`, `inf-03` y obliga a crear `inf-08`.
2. **No se halló una pauta oficial chilena de hitos del lenguaje** en la búsqueda. Habrá que revisar la norma técnica del Ministerio de Salud y el catálogo de prestaciones vigente antes de escribir `inf-01`. Los hitos de ASHA son para inglés estadounidense y no sirven para diagnosticar.
3. **Existen programas oficiales de lengua y cultura de pueblos originarios** (se localizaron Mapuche y Rapa Nui): los itinerarios `arn` y `rap` deben alinearse con ellos y con las comunidades.
4. **No se halló un programa oficial de lengua de señas chilena** para educación básica; sí un marco legal. El itinerario `csg` debe elaborarse con la comunidad sorda.
5. **Hay un debate real sobre sordera y lenguaje**; las fuentes de organizaciones de personas sordas son posiciones y deben contrastarse con otras perspectivas.
6. **El currículo de Lengua de 1° a 6° básico está en actualización**; antes de citarlo hay que confirmar la versión vigente.

### Integración con el programa de psicología

El [programa de psicología](https://github.com/vladimiracunadev-create/integral-psychology-program) ya tiene módulos que conviene enlazar en lugar de duplicar: [Desarrollo infantil](https://github.com/vladimiracunadev-create/integral-psychology-program/tree/main/curriculum/modulos/05-02-desarrollo-infantil), [Psicolingüística](https://github.com/vladimiracunadev-create/integral-psychology-program/tree/main/curriculum/modulos/04-07-psicolinguistica), [Evaluación infantojuvenil](https://github.com/vladimiracunadev-create/integral-psychology-program/tree/main/curriculum/modulos/07-05-evaluacion-infantojuvenil) y [Psicopatología infantil y adolescente](https://github.com/vladimiracunadev-create/integral-psychology-program/tree/main/curriculum/modulos/08-03-psicopatologia-infantil-y-adolescente). Los enlaces se comprobarán cuando se desarrollen los bloques.

## Otros vacíos relevantes

| Tema | Por qué importa | Estado |
|---|---|---|
| Lenguaje en la vejez, afasia y deterioro | Público de personas mayores; mantenimiento de idiomas | Propuesto: `vida-01` |
| Alfabetización de personas adultas | Acceso a la lectura y la escritura a cualquier edad | Sin propuesta; por evaluar |
| Lengua materna en la escuela (español como L1) | Hoy `es` es un itinerario de lengua, sin enfoque escolar | Propuesto: `inf-08` |
| Madres, padres y cuidadores como público | Principal entorno lingüístico de la infancia | Incluido en `inf-02` |
| Lingüística clínica y forense | Aplicaciones profesionales | Propuesto: `core-12` |
| Metodologías de enseñanza comparadas | Base del trabajo docente | Propuesto: `core-11` |
| Traducción e interpretación como bloques completos | Salida profesional | Propuesto: `trad-01` a `trad-03` |

El panorama completo contra el prompt maestro está en [Alcance ampliado](ALCANCE-AMPLIADO.md).

## Qué hace falta decidir

1. Aprobar los bloques `inf-01` a `inf-08` y `vida-01`.
2. Decidir si el desarrollo infantil entra **en el piloto** o corre en paralelo.
3. Identificar quién revisará este contenido: fonoaudiología, educación inicial, personas sordas y familias.
""")


    fr = '\n'.join(f"| {x['id']} | [{x['titulo']}]({x['url']}) | {x['institucion']} | {x['tipo']} | {', '.join('`'+b+'`' for b in x['bloques_relacionados'])} |" for x in fuentes)
    fd = '\n\n'.join(f"**{x['id']} · {x['titulo']}**\n\n- Enlace: <{x['url']}>\n- Consultada: {x['fecha_de_consulta']}\n- Lo que indica la búsqueda: {x['lo_que_dice_la_busqueda']}" for x in fuentes)
    doc('docs/REGISTRO-DE-FUENTES.md', 'Registro de fuentes localizadas', f"""
Fuentes halladas el **2026-12-28** para orientar el lenguaje infantil, la escuela y las lenguas comunitarias. Datos en [`catalog/fuentes.json`](../catalog/fuentes.json).

> [!WARNING]
> **Localizada no significa verificada.** Cada fuente apareció en resultados de búsqueda; **ninguna fue leída por completo**. Lo que se escribe sobre su contenido es lo que decían los resultados y debe confirmarse con el documento antes de citarlo como respaldo. Hoy hay 0 fuentes verificadas. Ver [Estándares de evidencia](ESTANDARES-DE-EVIDENCIA.md).

| ID | Fuente | Institución | Tipo | Bloques |
|---|---|---|---|---|
{fr}

## Detalle

{fd}

## Qué falta

- **Leer** cada documento y pasar la fuente a «verificada» con su edición exacta.
- Una **pauta oficial chilena de hitos del lenguaje**: no apareció; revisar el Ministerio de Salud y su catálogo de prestaciones vigente.
- **Programas de aimara y quechua** del sector de lengua indígena y un **programa oficial de lengua de señas chilena**: no se localizaron.
- Fuentes de **fonoaudiología chilena**, **educación inicial** y **personas sordas de Chile**, y literatura contraria o complementaria sobre sordera y lenguaje.
- Verificar el estado vigente de la **actualización curricular** de Lengua.
""")

    doc('docs/ANALISIS-CURRICULAR.md', 'Análisis curricular: qué enseña la escuela sobre el lenguaje', f"""
Qué dicen, según las fuentes localizadas ([registro](REGISTRO-DE-FUENTES.md)), los marcos oficiales sobre el lenguaje, y qué cambia en este programa. Todo lo que sigue está **por confirmar leyendo los documentos**.

## Chile

| Etapa | Cómo organiza el lenguaje | Fuente | Efecto en el programa |
|---|---|---|---|
| Educación parvularia (sala cuna, nivel medio y transición) | Ámbito **Comunicación Integral**, núcleo **Lenguaje Verbal**; para sala cuna se mencionan balbuceos, vocalizaciones y gestos para expresar emociones y necesidades | S-001, S-003 | `inf-01` y `inf-02` parten de los niveles de esta etapa |
| Educación básica, 1° a 6° | Lenguaje y Comunicación con tres ejes: **Lectura, Escritura y Comunicación oral** | S-004 | `inf-08` y `inf-03` |
| 1° básico | Objetivos de **conciencia fonológica**, concepto de lo impreso y principio alfabético, trabajados de forma articulada; evaluación formativa | S-005 | `inf-03`: contenidos y progresión |
| Lengua y cultura de pueblos originarios | Programas por pueblo y nivel (se localizaron Mapuche y Rapa Nui); ejes que incluyen lengua, tradición oral y literacidad | S-007, S-008 | Itinerarios `arn` y `rap`; `inf-04` |
| Estudiantes sordos | Marco legal que reconoce la LSCh como lengua; no se halló programa oficial de enseñanza | S-009 | `csg` y `inf-06`, con la comunidad sorda |
| Actualización curricular | Propuesta 1° básico a 2° medio en el CNED; estado por verificar | S-006 | No se cita como vigente hasta confirmar |

## Internacional

| Marco | Qué muestra | Fuente |
|---|---|---|
| Reino Unido, EYFS | Comunicación y lenguaje es una de las tres **áreas primarias** del aprendizaje temprano | S-020 |
| ASHA (EE. UU.) | Listas de hitos por rangos de edad, para inglés estadounidense; no diagnostican | S-010 |
| CATALISE | Consenso de expertos sobre el término y los criterios del trastorno del desarrollo del lenguaje | S-011, S-012 |

## Lo que se aprende de la comparación

1. **El lenguaje se trata como base de todo aprendizaje** desde la primera infancia, no como una materia escolar más. Justifica que el programa incluya bloques de infancia con prioridad alta.
2. **Hay una progresión reconocible:** comunicación temprana, lenguaje oral, conciencia fonológica, lectura y escritura. Los bloques `inf-01`, `inf-03` y `inf-08` la siguen, sin fijar edades propias.
3. **Los hitos de otros países y lenguas no son transferibles sin más:** ASHA lo advierte para lenguas distintas del inglés estadounidense. El programa no publicará hitos hasta contar con una fuente chilena o específica verificada.
4. **Lenguas originarias y de señas tienen un tratamiento propio** que exige comunidad y marco legal, no solo contenido.
5. **El currículo está cambiando:** hay que fechar y versionar cada cita.

## Qué se ajustó en el repositorio

- Bloques propuestos `inf-01` a `inf-08` con alineación a estas fuentes ([Propuesta de bloques](PROPUESTA-BLOQUES.md)).
- Fuentes de referencia curricular anotadas en el atlas para `es`, `arn`, `rap` y `csg` ([Atlas](ATLAS.md)).
- Roles sugeridos para el público de la infancia ([Roles](ROLES.md)).
- Nuevas decisiones pendientes en [Auditoría de contenido](AUDITORIA-DE-CONTENIDO.md).
""")

    # documentos preexistentes: se conserva el contenido, se añade cabecera
    for name, title in [('ESTANDAR-PEDAGOGICO', 'Estándar pedagógico'), ('GLOSARIO', 'Glosario'), ('FUENTES', 'Fuentes candidatas'), ('ESTADO', 'Estado actual')]:
        f = f'docs/{name}.md'
        txt = subprocess.run(['git', 'show', f'HEAD:{f}'], cwd=R, capture_output=True, text=True, check=True).stdout  # contenido original, sin tocar
        txt = re.sub(r'<!-- cabecera:inicio -->.*?<!-- cabecera:fin -->\n*(!\[[^\]]*\]\([^)]*\)\n+)*', '', txt, flags=re.S)
        txt = re.sub(r'\n*---\n\n<sub>Material educativo en preparación.*?</sub>\n*$', '', txt, flags=re.S)
        txt = re.sub(r'\n*<!-- extra:inicio -->.*?<!-- extra:fin -->\n*', '', txt, flags=re.S)
        txt = re.sub(r'^# .*\n+', '', txt, count=1) if txt.startswith('# ') else txt
        extra = ''
        if name == 'FUENTES':
            extra = """

<!-- extra:inicio -->
## Datos y herramientas de lingüística científica y computacional (candidatas)

Se **registran como candidatas**; **ninguna fue consultada, descargada ni instalada**, y la descripción de cada una es la recibida, sin verificar. Antes de usar o redistribuir cualquier dato, modelo o código hay que comprobar su licencia, edición y atribución.

| Recurso | Tipo | Alcance según su descripción | Uso previsto en el programa |
|---|---|---|---|
| [Glottolog](https://github.com/glottolog/glottolog) | Datos | Catálogo científico mundial de lenguas y familias | Base natural del [atlas](ATLAS.md): clasificación e identificadores (§7) |
| [WALS](https://github.com/cldf-datasets/wals) | Datos | Atlas mundial de estructuras lingüísticas | Tipología y atlas; apoyo a `core-03-009` Tipología lingüística |
| [Universal Dependencies](https://github.com/UniversalDependencies/docs) | Datos y documentación | Análisis gramatical comparativo entre idiomas | Gramática comparada, corpus anotados (`core-08-005`) y ejercicios de análisis |
| [Stanza](https://github.com/stanfordnlp/stanza) | Herramienta | Análisis morfológico, sintáctico y procesamiento multilingüe | Bloque propuesto `ia-01`: laboratorios de PLN multilingüe |
| [spaCy](https://github.com/explosion/spaCy) | Herramienta | Procesamiento avanzado del lenguaje natural | Bloque propuesto `ia-01` y lingüística computacional |
| [spaCy Course](https://github.com/explosion/spacy-course) | Material educativo | Curso de procesamiento del lenguaje natural | Referencia pedagógica; **no se copia su contenido**, se enlaza |

### Reglas de uso

- **Datos** (Glottolog, WALS, UD): se cargarán al atlas solo con licencia verificada, atribución y fecha de consulta; mientras tanto el atlas contiene solo nombres.
- **Herramientas** (Stanza, spaCy): son opcionales, locales y de código abierto en principio; el programa **no depende de un proveedor comercial** y, si se agregan dependencias, se gestionan con `uv`.
- Las herramientas no son fuentes de contenido: no sustituyen la revisión de hablantes y lingüistas.
- Cobertura por lengua: los modelos y corpus no existen para todas las lenguas del programa (especialmente indígenas y de señas); eso se documentará lengua por lengua sin suponerlo.
<!-- extra:fin -->
"""
        elif name == 'ESTADO':
            extra = f"\n\n<!-- extra:inicio -->\n| Indicador | Valor |\n|---|---:|\n| Itinerarios de lengua | {N_LANGS} |\n| Bloques | {N_BLOCKS} |\n| Clases planificadas | {n(N_ROWS)} |\n| Borrador | 0 |\n| Revisadas | 0 |\n| Publicadas | 0 |\n\nVersión {VERSION}. Más en [Estados](ESTADOS.md) y [Aprobación](APROBACION.md).\n<!-- extra:fin -->\n"
        sl = slugify(f); banner(sl, title, 'Documento del programa'); write(f, header(f, title, f'assets/docs/{sl}.svg') + txt.strip('\n') + extra + footer(f))


    write('STATUS.md', f"""# STATUS — Programa Integral de Poliglotismo y Lingüística

Versión {VERSION} · 2026-12-28 · generado desde `catalog/`. [Estados](docs/ESTADOS.md) · [Aprobación](docs/APROBACION.md)

| Indicador | Valor |
|---|---:|
| Itinerarios de lengua planificados | {N_LANGS} |
| Lenguas solo en el atlas | {N_ATLAS_LANG} (+ {N_ATLAS_GRP} grupos por especificar) |
| Idiomas documentados (con datos verificados) | 0 |
| Idiomas desarrollados | 0 |
| Bloques planificados | {N_BLOCKS} |
| Bloques desarrollados | 0 |
| Clases planificadas | {n(N_ROWS)} |
| Clases completas | 0 |
| Clases en desarrollo o borrador | 0 |
| Pruebas automáticas | 16 |
| Recursos visuales pedagógicos | 0 |
| Recursos de audio | 0 |
| Ejercicios | 0 |
| Evaluaciones | 0 |
| Glosarios | 1 (6 términos) |
| Proyectos | 0 |
| Fuentes verificadas | 0 |
| Avance de contenido | 0 % |

**Avance de contenido 0 %:** la estructura está catalogada, pero ninguna clase tiene contenido educativo.

## Errores y límites conocidos

- Títulos de clase de los {N_LANGS} itinerarios con plantilla genérica.
- Alcance previo no recuperado; [cotejo con el prompt vigente](docs/ALCANCE-AMPLIADO.md).
- Sin revisión de hablantes ni de comunidades.

## Próximas tareas

0. Decidir los bloques de lenguaje infantil `inf-01` a `inf-08` ([Auditoría](docs/AUDITORIA-DE-CONTENIDO.md)).
1. Investigar el inglés y proponer sus títulos nuevos para revisión ([Aprobación](docs/APROBACION.md)).
2. Definir el equipo de revisión del piloto.
3. Cargar datos verificados del atlas para `en` (Glottolog, WALS, UNESCO).
4. Redactar el piloto solo con los títulos aprobados.
""")

    write('CONTRIBUTING.md', f"""# Contribuir

Gracias por querer ayudar. Antes de modificar, lee [AGENTS.md](AGENTS.md), el [README](README.md), el [prompt maestro](PROMPT-MAESTRO.md), el [estándar](docs/ESTANDAR-PEDAGOGICO.md) y los catálogos.

## Reglas

1. No romper navegación ni IDs; los cambios de estructura llevan migración explícita.
2. No borrar contenido previo.
3. No inventar fuentes, transcripciones, certificaciones, pronunciaciones ni traducciones.
4. Una ficha no es una clase terminada.
5. Respetar licencias, consentimiento y autoridad comunitaria.
6. Cada lote actualiza catálogo, visor, rutas, glosario, documentación, pruebas y estado.

## Flujo

```bash
python3 scripts/build_docs.py   # regenera documentación derivada del catálogo
python3 scripts/validate.py     # debe terminar en verde
```

## Cómo ayudar hoy

- **Hablantes y lingüistas:** revisar la lista de lenguas y los títulos de su itinerario ([Aprobación](docs/APROBACION.md)).
- **Docentes:** revisar el [estándar](docs/ESTANDAR-PEDAGOGICO.md) y la [estructura de clase](docs/ESTRUCTURA-DE-CLASE.md).
- **Comunidades:** ver [Ética y comunidades](docs/ETICA-Y-COMUNIDADES.md).
""")

    write('CHANGELOG.md', f"""# Cambios

## {VERSION} — 2026-12-28 (preliminar, sin clases desarrolladas)

- Catálogo: {N_LANGS} itinerarios, {N_BLOCKS} bloques, {n(N_ROWS)} fichas planificadas.
- Visor offline del catálogo y validador con CI.
- Documentación: README, cómo funciona, estructura de clase, estados, herramientas, aprobación, rutas con bloques concretos, accesibilidad, ética y preguntas frecuentes.
- Navegación anterior/siguiente en fichas y bloques; página por itinerario.
- Diagramas SVG generados desde el catálogo.
- Licencias: MIT para el código y CC BY-SA 4.0 para el contenido.
- Prompt maestro ampliado, atlas (solo nombres), 12 estados, STATUS y registro de decisiones.
- Catálogos de 32 roles y 24 certificaciones (sin datos verificados) y propuesta de bloques nuevos (sin crear).
- Visor offline con búsqueda sin tildes, filtros por itinerario y nivel, atlas, roles y certificaciones.
- Pruebas unitarias (`tests/`) integradas en la CI.
- Paridad documental con los otros programas: pie de página con comunidad, banner por documento, alcance, gobernanza, guías del estudiante y del formador, metodología, competencias, evidencia, cobertura, validación, soporte, seguridad, código de conducta, CITATION.cff, auditoría de licencias, marcas y plantillas de GitHub.
""")

    write('ROADMAP.md', f"""# Hoja de ruta

| Fase | Qué se hace | Estado |
|---|---|---|
| 0 | Catálogo, fichas, visor, validador, documentación | ✅ Hecha ({VERSION}) |
| 1 | **Aprobación** del programa y de las decisiones de [Aprobación](docs/APROBACION.md) | ✅ Hecha (2026-12-28) |
| 2 | Cotejo con la propuesta previa, si se recupera, y reporte de diferencias | ⏳ Pendiente |
| 3 | Lote piloto (`core-01` y `en`): investigación, propuesta de títulos, borradores | ⏳ Siguiente |
| 4 | Revisión de hablantes y lingüistas del piloto | ⏳ Pendiente |
| 5 | Publicación del piloto y herramientas mínimas (lector, SRS, ejercicios) | ⏳ Pendiente |
| 6 | Escalado por lotes, con registro de pendientes | ⏳ Pendiente |
| 7 | Herramientas avanzadas: diccionario, corpus, audio segmentado, tutor IA opcional | ⏳ Pendiente |

Ninguna fase posterior a la 0 está iniciada.
""")


VISOR = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Programa Integral de Poliglotismo y Lingüística · Visor</title>
<style>
:root{--bg:#f2f5f8;--card:#fff;--ink:#1b2a3a;--mut:#5b6b7c;--line:#d9e0e8;--acc:#1d4ed8;--ok:#15803d;--warn:#b45309}
@media(prefers-color-scheme:dark){:root{--bg:#0f1b2a;--card:#162538;--ink:#e6edf5;--mut:#9fb0c3;--line:#2a3d55;--acc:#7aa7ff;--ok:#4ade80;--warn:#fbbf24}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,Segoe UI,sans-serif}
header{background:#0f2a43;color:#fff;padding:28px 20px}header h1{margin:0 0 6px;font-size:1.6rem}header p{margin:0;color:#bae6fd}
main{max-width:1150px;margin:0 auto;padding:18px}
.banner{background:var(--card);border-left:5px solid var(--warn);padding:12px 16px;border-radius:8px;margin-bottom:16px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:16px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px;text-align:center}.stat b{display:block;font-size:1.6rem}
nav[role=tablist]{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px}
nav button{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:8px 14px;border-radius:999px;cursor:pointer;font:inherit}
nav button[aria-selected=true]{background:var(--acc);color:#fff;border-color:var(--acc)}
.controls{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px}
.controls input,.controls select{padding:10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);font:inherit;min-width:180px}
.controls input{flex:1}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px}
.card h3{margin:0 0 4px;font-size:1.02rem}.meta{color:var(--mut);font-size:.88rem}
.tag{display:inline-block;padding:1px 8px;border-radius:999px;font-size:.78rem;border:1px solid var(--line);color:var(--mut);margin-right:4px}
.tag.p{color:var(--warn);border-color:var(--warn)}
details summary{cursor:pointer;color:var(--acc);margin-top:6px}ol{padding-left:22px;margin:8px 0 0}a{color:var(--acc)}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;font-size:.93rem}th{background:rgba(127,127,127,.12)}
footer{max-width:1150px;margin:10px auto 40px;padding:0 18px;color:var(--mut);font-size:.88rem}
.sr{position:absolute;left:-9999px}
</style></head><body>
<header><h1>Programa Integral de Poliglotismo y Lingüística</h1><p>Visor offline del catálogo · lenguas humanas, no lenguajes de programación</p></header>
<main>
<div class="banner"><b>Estado honesto:</b> las clases de este visor son <b>fichas planificadas</b>. Ninguna está desarrollada, revisada ni publicada. <a href="__REPOURL__#readme">Documentación</a> · <a href="__REPOURL__/blob/main/docs/ESTADOS.md">Estados</a> · <a href="__REPOURL__/blob/main/docs/APROBACION.md">Aprobación</a></div>
<div class="stats" id="stats"></div>
<nav role="tablist" aria-label="Secciones"></nav>
<div id="panel"></div>
</main>
<footer>Versión __VERSION__ · Generado desde <code>catalog/</code> con <code>scripts/build_docs.py</code> · No requiere conexión · Código MIT · Contenido CC BY-SA 4.0</footer>
<script>
const D=__DATA__;
const REPO="__REPOURL__/blob/main/";
const $=(s,e=document)=>e.querySelector(s);
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const norm=t=>String(t).toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');
const LV=['Inicio','Básico','Intermedio','Intermedio avanzado','Avanzado','Dominio'];
const nf=n=>n.toLocaleString('es-CL');
$('#stats').innerHTML=[[D.langs.length,'itinerarios'],[D.blocks.length,'bloques'],[nf(D.rows.length),'clases planificadas'],[0,'clases desarrolladas'],[D.atlas.filter(a=>a.r==='solo atlas'&&a.t==='lengua').length,'lenguas solo en atlas']].map(([v,l])=>`<div class="stat"><b>${v}</b>${l}</div>`).join('');
const tabs=[['prog','Programa'],['atlas','Atlas'],['roles','Roles'],['cert','Certificaciones']];
const nav=$('nav');
nav.innerHTML=tabs.map(([k,l],i)=>`<button role="tab" id="t-${k}" data-k="${k}" aria-selected="${i==0}">${l}</button>`).join('');
nav.addEventListener('click',e=>{const b=e.target.closest('button');if(b)show(b.dataset.k)});
function show(k){nav.querySelectorAll('button').forEach(b=>b.setAttribute('aria-selected',b.dataset.k===k));({prog,atlas,roles,cert})[k]()}
function blockCard(b){const rs=D.rows.filter(r=>r.b===b.id);const tr=b.t;
 return `<div class="card"><h3>${esc(b.title)}</h3><div class="meta"><span class="tag">${esc(b.id)}</span><span class="tag p">planificada</span> ${b.count} clases</div>
 <details><summary>Ver clases</summary><ol>${rs.map(r=>`<li><a href="${REPO}curriculum/${tr}/${b.id}/${String(r.n).padStart(3,'0')}.md">${esc(r.t)}</a></li>`).join('')}</ol></details>
 <div class="meta" style="margin-top:6px"><a href="${REPO}curriculum/${tr}/${b.id}/README.md">Guía del bloque</a></div></div>`}
function prog(){
 $('#panel').innerHTML=`<div class="controls"><label class="sr" for="q">Buscar</label><input id="q" type="search" placeholder="Buscar clase, bloque o lengua…">
 <select id="tr" aria-label="Itinerario"><option value="">Todos los itinerarios</option><option value="core">Núcleo común</option>${D.langs.map(l=>`<option value="${l.code}">${esc(l.name)}</option>`).join('')}</select>
 <select id="lv" aria-label="Nivel"><option value="">Todos los niveles</option>${LV.map((l,i)=>`<option value="${i+1}">${i+1} · ${l}</option>`).join('')}</select></div>
 <div class="meta" id="cnt"></div><div class="grid" id="g"></div>`;
 const run=()=>{const q=norm($('#q').value.trim()),t=$('#tr').value,lv=$('#lv').value;
  const ok=b=>(!t||b.t===t)&&(!lv||(b.t!=='core'&&b.id.endsWith('-0'+lv)))&&(!q||norm(b.title+' '+b.id).includes(q)||D.rows.some(r=>r.b===b.id&&norm(r.t).includes(q)));
  const bs=D.blocks.filter(ok);$('#cnt').textContent=bs.length+' bloques';$('#g').innerHTML=bs.map(blockCard).join('')||'<p>Sin resultados.</p>'};
 ['q','tr','lv'].forEach(i=>$('#'+i).addEventListener('input',run));run()}
function atlas(){
 $('#panel').innerHTML=`<div class="controls"><input id="q" type="search" placeholder="Buscar lengua o grupo…"><select id="r"><option value="">Todos los registros</option><option>itinerario planificado</option><option>solo atlas</option></select></div>
 <p class="meta">Solo nombres y grupos; ningún dato (hablantes, vitalidad, familia…) ha sido verificado todavía.</p><div id="tb"></div>`;
 const run=()=>{const q=norm($('#q').value),r=$('#r').value;const a=D.atlas.filter(x=>(!r||x.r===r)&&(!q||norm(x.n+' '+(x.g||'')).includes(q)));
  $('#tb').innerHTML=`<table><tr><th>Lengua</th><th>Grupo</th><th>Registro</th></tr>${a.map(x=>`<tr><td>${esc(x.n)}${x.c?` <span class="tag">${x.c}</span>`:''}</td><td>${esc(x.g||'—')}</td><td>${esc(x.r)}</td></tr>`).join('')}</table>`};
 $('#q').addEventListener('input',run);$('#r').addEventListener('input',run);run()}
function roles(){$('#panel').innerHTML=`<p class="meta">Roles del prompt maestro. Ninguno tiene aún todos sus campos completos.</p><table><tr><th>Rol</th><th>Ruta actual</th></tr>${D.roles.map(r=>`<tr><td>${esc(r.n)}</td><td>${esc(r.r||'— sin ruta definida')}</td></tr>`).join('')}</table>`}
function cert(){$('#panel').innerHTML=`<p class="meta">Datos por verificar con fuente oficial; no se declaran equivalencias.</p><table><tr><th>Certificación</th><th>Idioma</th><th>Estado</th></tr>${D.certs.map(c=>`<tr><td>${esc(c.n)}</td><td>${esc(c.l)}</td><td>por verificar</td></tr>`).join('')}</table>`}
prog();
</script></body></html>
"""

def visor():
    data = {
     'blocks': [{'id': b['id'], 'title': b['title'], 't': b['track'], 'count': b['count']} for b in blocks],
     'rows': [{'b': r['block'], 'n': r['number'], 't': r['title']} for r in rows],
     'langs': [{'code': l['code'], 'name': l['name']} for l in langs],
     'atlas': [{'n': a['name'], 'c': a['code'], 'g': a['group'], 'r': a['registro'], 't': a.get('tipo')} for a in atlas],
     'roles': [{'n': x['rol'], 'r': x['ruta_actual']} for x in roles],
     'certs': [{'n': x['nombre'], 'l': x['idioma']} for x in certs]}
    html_ = (VISOR.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
             .replace('__REPOURL__', f'https://github.com/{REPO}').replace('__VERSION__', VERSION))
    write('index.html', html_)

# ---------------------------------------------------------------- main
def main():
    for name, fn in [('portada', svg_portada), ('estructura', svg_estructura), ('flujo-clase', svg_flujo), ('estados', svg_estados), ('niveles', svg_niveles)]:
        write(f'assets/{name}.svg', fn())
    write('README.md', readme())
    index_md(); itinerary_pages(); docs(); navigation(); visor()
    print('Documentación generada.')
main()

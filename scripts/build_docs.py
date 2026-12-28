#!/usr/bin/env python3
"""Genera README, índices, SVG, documentación y navegación a partir de catalog/.
Idempotente: ejecutar y luego `git diff --exit-code` no debe mostrar cambios."""
import json, re, html, subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[1]
blocks = json.loads((R/'catalog/blocks.json').read_text())
rows = json.loads((R/'catalog/curriculum.json').read_text())
langs = json.loads((R/'catalog/languages.json').read_text())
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
     f"[![contenido](https://img.shields.io/badge/contenido-CC%20BY--SA%204.0-3fb950?style=flat-square)]({p('LICENSE')})"])
def navbar(frm):
    p = lambda x: rel(frm, x)
    return (f"[🏠 Inicio]({p('README.md')}) · [👋 Empieza aquí]({p('docs/EMPIEZA-AQUI.md')}) · [⚙️ Cómo funciona]({p('docs/COMO-FUNCIONA.md')}) · [📋 Clases]({p('curriculum/INDEX.md')}) · "
            f"[🧭 Rutas]({p('docs/RUTAS.md')}) · [📖 Docs]({p('docs/README.md')}) · [📚 Glosario]({p('docs/GLOSARIO.md')}) · [❓ FAQ]({p('docs/PREGUNTAS-FRECUENTES.md')})")
def header(frm, title, img=None):
    s = f"<!-- cabecera:inicio -->\n<div align=\"center\">\n\n# {title}\n\n**Programa Integral de Poliglotismo y Lingüística · {N_LANGS} itinerarios · {N_BLOCKS} bloques · {n(N_ROWS)} clases planificadas**\n\n{badges(frm)}\n\n{navbar(frm)}\n\n</div>\n\n---\n<!-- cabecera:fin -->\n\n"
    if img: s += f"![{title}]({rel(frm, img)})\n\n"
    return s
def footer(frm):
    return f"\n---\n\n<sub>Material educativo en preparación. Ninguna clase está desarrollada ni validada aún. [Estados]({rel(frm,'docs/ESTADOS.md')}) · [Ética y comunidades]({rel(frm,'docs/ETICA-Y-COMUNIDADES.md')}) · [Licencia]({rel(frm,'LICENSE')})</sub>\n"
def doc(path, title, body, img=None):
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
> **Compuerta de aprobación:** no se desarrollará ninguna clase hasta que el programa sea revisado y aprobado. Qué se revisa y qué falta decidir: [Aprobación](docs/APROBACION.md).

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
| Aprobar el programa | [✅ Aprobación](docs/APROBACION.md) · [🗺️ Hoja de ruta](ROADMAP.md) |
| Adaptar por edad y accesibilidad | [♿ Accesibilidad y edades](docs/ACCESIBILIDAD-Y-EDADES.md) |
| Ética, consentimiento y comunidades | [🤝 Ética y comunidades](docs/ETICA-Y-COMUNIDADES.md) |
| Dudas | [❓ Preguntas frecuentes](docs/PREGUNTAS-FRECUENTES.md) · [📚 Glosario](docs/GLOSARIO.md) |
| Contribuir | [🤝 Contribuir](CONTRIBUTING.md) · [📝 Cambios](CHANGELOG.md) · [🧭 Prompt maestro](PROMPT-MAESTRO.md) |

## 🔧 Validar y regenerar

```bash
python3 scripts/validate.py      # valida catálogo, fichas, enlaces, navegación y cifras
python3 scripts/build_docs.py    # regenera README, índices, SVG y navegación desde catalog/
```

Las cifras de esta página salen del catálogo; no se editan a mano.

## 📄 Licencia

Contenido bajo [CC BY-SA 4.0](LICENSE). Materiales de terceros, textos de comunidades y audios futuros conservan su licencia, consentimiento y autoridad comunitaria.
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
        s = header(f, f"Itinerario: {l['name']}")
        s += f"| Dato | Valor |\n|---|---|\n| Código | `{l['code']}` |\n| Familia | {l['family']} |\n| Escritura | {l['script']} |\n| Referencia de niveles | {l['reference']} |\n| Estado de la propuesta | {l['status']} |\n| Clases planificadas | {sum(b['count'] for b in bl)} |\n\n> [!NOTE]\n> {cav.replace(chr(10)+chr(10), chr(10)+'> ')}\n\n"
        s += "## Los seis bloques\n\n| Nivel | Bloque | Clases | Estado |\n|---|---|---:|---|\n"
        for i, b in enumerate(bl): s += f"| {i+1} · {LEVELS[i]} | [{b['id']}]({b['id']}/README.md) | {b['count']} | planificada |\n"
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

| Estado | Condición para entrar | Quién lo decide |
|---|---|---|
| planificada | Existe la ficha con título y resultado esperado | Catálogo |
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

## Secciones obligatorias

| # | Sección | Contenido mínimo |
|---|---|---|
| 1 | Datos | ID, bloque, estado, versión, autoría y revisión |
| 2 | Objetivo y prerrequisitos | Qué se logra y qué se necesita antes |
| 3 | Definición simple y formal | Dos niveles de explicación |
| 4 | Desarrollo | Fundamentos con ≥ 5.000 palabras sustantivas en total |
| 5 | Ejemplos graduados | Originales, de simple a complejo |
| 6 | Errores frecuentes y comparación | Con otras lenguas y variedades |
| 7 | Diagramas | Hasta 3 SVG originales, solo cuando aportan |
| 8 | Ejercicios resueltos | Al menos 5, con criterios |
| 9 | Audio o video | Propio o autorizado, con **transcripción y velocidad**; en lenguas de señas, video visogestual |
| 10 | Prácticas autónomas | Con rúbrica |
| 11 | Edades y accesibilidad | Actividades adaptadas ([detalle](ACCESIBILIDAD-Y-EDADES.md)) |
| 12 | Evaluación | Por destreza, con criterios |
| 13 | Glosario | Simple y formal |
| 14 | Fuentes | Trazables, con licencia y edición; nada inventado |
| 15 | Incertidumbres | Lo que no se pudo verificar |
| 16 | Conexiones y navegación | Anterior, siguiente, bloque, rutas |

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

    write('docs/plantillas/PLANTILLA-CLASE.md', """# [Título de la clase]

ID: `<bloque>-<NNN>` · Estado: borrador · Versión: 0.0.0 · Autoría: … · Revisión: pendiente

## 1. Objetivo y prerrequisitos
## 2. Definición simple y definición formal
## 3. Desarrollo (≥ 5.000 palabras sustantivas)
## 4. Ejemplos graduados
## 5. Errores frecuentes y comparación interlingüística
## 6. Diagramas (hasta 3 SVG originales, si aportan)
## 7. Ejercicios resueltos (≥ 5, con criterios)
## 8. Audio o video (fuente, licencia, transcripción, velocidad)
## 9. Prácticas autónomas y rúbrica
## 10. Actividades por edad y accesibilidad
## 11. Evaluación por destreza
## 12. Glosario simple y formal
## 13. Fuentes trazables (autor, edición, URL, licencia, fecha de consulta)
## 14. Incertidumbres y pendientes de revisión
## 15. Navegación (anterior · bloque · siguiente)
""")
    write('docs/plantillas/PLANTILLA-GUIA-BLOQUE.md', """# [Título del bloque]

Código: `<bloque>` · Estado: borrador · Revisión: pendiente

## 1. Objetivo del bloque y a quién sirve
## 2. Mapa de clases y progresión (sin repetir el contenido de las clases; ≥ 5.000 palabras)
## 3. Particularidades de la lengua: escritura o señas, sonidos, variedades, registros
## 4. Evaluación del bloque por destreza
## 5. Materiales, audio y corpus con licencia
## 6. Rutas en las que participa
## 7. Fuentes e incertidumbres
## 8. Navegación
""")

    doc('docs/ESTADOS.md', 'Estados: qué es real y qué es plan', f"""
![Estados](../assets/estados.svg)

## Estados de una clase

| Estado | Significado | Clases hoy |
|---|---|---:|
| planificada | Ficha con título y resultado esperado; **no es una clase** | {n(N_ROWS)} |
| borrador | Contenido escrito, sin revisión externa | 0 |
| revisada | Revisada por hablantes y lingüistas, con incertidumbres declaradas | 0 |
| publicada | Cumple el estándar y pasa validadores y revisión visual | 0 |

## Estados de los componentes

| Componente | Estado |
|---|---|
| Catálogo y fichas | Existe |
| Navegación anterior / siguiente | Existe |
| Visor offline (filtro de catálogo) | Existe |
| Validador y CI | Existe |
| Clases, guías de bloque, audio, ejercicios | **No existen** |
| Herramientas de estudio (lector, diccionario, SRS…) | **No existen** ([detalle](HERRAMIENTAS.md)) |
| Fuentes verificadas | **Ninguna** consultada |
| Revisión externa | **Pendiente** |

El catálogo trae a las {n(N_ROWS)} fichas como `planificada`; el validador rechaza cualquier otro estado hasta que existan los criterios para otorgarlo.
""", 'assets/estados.svg')

    doc('docs/HERRAMIENTAS.md', 'Herramientas de estudio', """
Esta tabla declara **qué existe y qué no**. Ninguna herramienta marcada ❌ está implementada.

| Herramienta | Para qué serviría | Estado |
|---|---|---|
| Visor del catálogo (`index.html`) | Explorar bloques y fichas, con filtro por idioma | ✅ Existe |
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
**Compuerta:** no se desarrolla ninguna clase hasta que este programa sea aprobado.

## Qué se pide aprobar

| # | Decisión | Propuesta actual | ¿Aprobada? |
|---|---|---|---|
| 1 | Lista de {N_LANGS} lenguas | [`languages.json`](../catalog/languages.json) | Pendiente |
| 2 | Estructura: núcleo común + 6 bloques por lengua | {len(core)} + {N_LANGS}×6 = {N_BLOCKS} bloques | Pendiente |
| 3 | Cantidad de clases por bloque | {n(N_ROWS)} fichas ({N_CORE_ROWS} núcleo, {n(N_LANG_ROWS)} lenguas) | Pendiente |
| 4 | Estándar pedagógico | 5.000 palabras por clase y guía, ≥ 5 ejercicios resueltos, audio con transcripción | Pendiente |
| 5 | Rutas | [10 rutas](RUTAS.md) | Pendiente |
| 6 | Licencia del contenido | CC BY-SA 4.0 (elegida provisionalmente) | Pendiente |
| 7 | Lote piloto | Propuesta: `core-01` (9 clases) y un itinerario completo a decidir | Pendiente |

## Dimensión del esfuerzo

A 5.000 palabras por clase, {n(N_ROWS)} clases suman unas **{n(N_ROWS*5000)} palabras**, y las {N_BLOCKS} guías de bloque agregan otras **{n(N_BLOCKS*5000)}**: unos **{n((N_ROWS+N_BLOCKS)*5000)}** en total, con revisión de hablantes por lengua. Por eso se avanza por lotes.

## Diferencias y límites conocidos (transparencia)

- **Alcance previo no recuperado:** no se encontró el texto exacto de la propuesta anterior. Lista de lenguas, cifras y estructura son una **reconstrucción**. Si dispones de la propuesta original, debe cotejarse; las diferencias se reportarán y **no se borrará ninguna clase**.
- **Títulos con plantilla:** en los 33 itinerarios, los títulos de clase siguen una plantilla común y no reflejan aún la realidad de cada lengua (por ejemplo, «sistema de escritura o señas» aparece también en Inglés). Deben adaptarse por lengua en la investigación previa, **sin cambiar IDs**: si cambia el orden o el alcance se registra una migración.
- **Fuentes:** la lista de [fuentes candidatas](FUENTES.md) **no fue consultada**.
- **Revisión externa:** ninguna lengua fue revisada por hablantes. Las lenguas indígenas y la lengua de señas requieren participación comunitaria desde el inicio.
- **Lenguas añadidas o faltantes:** se añadirán cuando la evidencia lo justifique, con aprobación.

## Qué ocurre al aprobar

1. Se congela la lista de lenguas y la estructura.
2. Se define el lote piloto y su equipo de revisión.
3. Se investiga la lengua del piloto y se adaptan sus títulos.
4. Se redacta, revisa, valida y publica el piloto; solo entonces se escala.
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

    # docs/README índice
    doc('docs/README.md', 'Documentación', """
| Documento | Para qué sirve |
|---|---|
| [Empieza aquí](EMPIEZA-AQUI.md) | Primeros pasos según quién eres |
| [Cómo funciona](COMO-FUNCIONA.md) | Cómo se arma, procesa y publica |
| [Estructura de una clase](ESTRUCTURA-DE-CLASE.md) | Plantilla de clase desarrollada |
| [Estándar pedagógico](ESTANDAR-PEDAGOGICO.md) | Requisitos de calidad |
| [Estados](ESTADOS.md) | Qué es real y qué es plan |
| [Estado actual](ESTADO.md) | Resumen del avance |
| [Herramientas](HERRAMIENTAS.md) | Qué existe y qué no |
| [Aprobación](APROBACION.md) | Decisiones pendientes y límites conocidos |
| [Rutas](RUTAS.md) | Recorridos con bloques concretos |
| [Accesibilidad y edades](ACCESIBILIDAD-Y-EDADES.md) | Adaptaciones |
| [Ética y comunidades](ETICA-Y-COMUNIDADES.md) | Consentimiento y autoridad comunitaria |
| [Fuentes](FUENTES.md) | Fuentes candidatas (sin verificar) |
| [Glosario](GLOSARIO.md) | Términos simples y formales |
| [Preguntas frecuentes](PREGUNTAS-FRECUENTES.md) | Dudas comunes |
| [Plantilla de clase](plantillas/PLANTILLA-CLASE.md) · [Plantilla de guía](plantillas/PLANTILLA-GUIA-BLOQUE.md) | Moldes de redacción |
""")

    # documentos preexistentes: se conserva el contenido, se añade cabecera
    for name, title in [('ESTANDAR-PEDAGOGICO', 'Estándar pedagógico'), ('GLOSARIO', 'Glosario'), ('FUENTES', 'Fuentes candidatas'), ('ESTADO', 'Estado actual')]:
        f = f'docs/{name}.md'
        txt = subprocess.run(['git', 'show', f'HEAD:{f}'], cwd=R, capture_output=True, text=True, check=True).stdout  # contenido original, sin tocar
        txt = re.sub(r'<!-- cabecera:inicio -->.*?<!-- cabecera:fin -->\n*', '', txt, flags=re.S)
        txt = re.sub(r'\n*---\n\n<sub>Material educativo en preparación.*?</sub>\n*$', '', txt, flags=re.S)
        txt = re.sub(r'\n*<!-- extra:inicio -->.*?<!-- extra:fin -->\n*', '', txt, flags=re.S)
        txt = re.sub(r'^# .*\n+', '', txt, count=1) if txt.startswith('# ') else txt
        extra = ''
        if name == 'ESTADO':
            extra = f"\n\n<!-- extra:inicio -->\n| Indicador | Valor |\n|---|---:|\n| Itinerarios de lengua | {N_LANGS} |\n| Bloques | {N_BLOCKS} |\n| Clases planificadas | {n(N_ROWS)} |\n| Borrador | 0 |\n| Revisadas | 0 |\n| Publicadas | 0 |\n\nVersión {VERSION}. Más en [Estados](ESTADOS.md) y [Aprobación](APROBACION.md).\n<!-- extra:fin -->\n"
        write(f, header(f, title) + txt.strip('\n') + extra + footer(f))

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
- Licencia CC BY-SA 4.0 (provisional).
""")

    write('ROADMAP.md', f"""# Hoja de ruta

| Fase | Qué se hace | Estado |
|---|---|---|
| 0 | Catálogo, fichas, visor, validador, documentación | ✅ Hecha ({VERSION}) |
| 1 | **Aprobación** del programa y de las decisiones de [Aprobación](docs/APROBACION.md) | ⏳ Pendiente |
| 2 | Cotejo con la propuesta previa, si se recupera, y reporte de diferencias | ⏳ Pendiente |
| 3 | Lote piloto: investigación, adaptación de títulos, borradores | ⏳ Pendiente |
| 4 | Revisión de hablantes y lingüistas del piloto | ⏳ Pendiente |
| 5 | Publicación del piloto y herramientas mínimas (lector, SRS, ejercicios) | ⏳ Pendiente |
| 6 | Escalado por lotes, con registro de pendientes | ⏳ Pendiente |
| 7 | Herramientas avanzadas: diccionario, corpus, audio segmentado, tutor IA opcional | ⏳ Pendiente |

Ninguna fase posterior a la 0 está iniciada.
""")

# ---------------------------------------------------------------- main
def main():
    for name, fn in [('portada', svg_portada), ('estructura', svg_estructura), ('flujo-clase', svg_flujo), ('estados', svg_estados), ('niveles', svg_niveles)]:
        write(f'assets/{name}.svg', fn())
    write('README.md', readme())
    index_md(); itinerary_pages(); docs(); navigation()
    print('Documentación generada.')
main()

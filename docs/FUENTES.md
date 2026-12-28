<!-- cabecera:inicio -->
<div align="center">

# Fuentes candidatas

**Programa Integral de Poliglotismo y Lingüística · 33 itinerarios · 208 bloques · 2.105 clases planificadas**

[![versión](https://img.shields.io/badge/versión-0.1.0-e67e22?style=flat-square)](../CHANGELOG.md) [![clases](https://img.shields.io/badge/clases%20planificadas-2105-1d4ed8?style=flat-square)](../curriculum/INDEX.md) [![desarrolladas](https://img.shields.io/badge/desarrolladas-0-b91c1c?style=flat-square)](ESTADOS.md) [![contenido](https://img.shields.io/badge/contenido-CC%20BY--SA%204.0-3fb950?style=flat-square)](../LICENSE-CONTENT.md) [![código](https://img.shields.io/badge/código-MIT-0f766e?style=flat-square)](../LICENSE)

[🏠 Inicio](../README.md) · [👋 Empieza aquí](EMPIEZA-AQUI.md) · [⚙️ Cómo funciona](COMO-FUNCIONA.md) · [📋 Clases](../curriculum/INDEX.md) · [🧭 Rutas](RUTAS.md) · [📖 Docs](README.md) · [📚 Glosario](GLOSARIO.md) · [❓ FAQ](PREGUNTAS-FRECUENTES.md)

</div>

---
<!-- cabecera:fin -->

![Fuentes candidatas](../assets/docs/fuentes.svg)

Verificar vigencia, edición, URL, licencias y pertinencia antes de citar. No se han consultado en esta generación.
- Consejo de Europa: CEFR Companion Volume y descriptores.
- International Phonetic Association: tabla AFI.
- Glottolog, WALS, PHOIBLE, Universal Dependencies: clasificación, tipología, fonología y corpus.
- Instituto Cervantes, Goethe-Institut, France Éducation international, British Council: referentes pedagógicos y certificaciones.
- Organismos oficiales de HSK, JLPT, TOPIK y otros: niveles y exámenes específicos.
- UNESCO: diversidad lingüística y lenguas en peligro.
- Instituciones chilenas y organizaciones de hablantes de Mapudungun, Aimara, Quechua, Rapa Nui y LSCh: validar con fuentes comunitarias.
- Corpus y diccionarios por lengua: registrar licencia, variedad, edición y procedencia.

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

---

<sub>Material educativo en preparación: ninguna clase está desarrollada ni validada aún. No reemplaza docencia, certificación oficial ni acreditación profesional. [Seguridad y límites](SEGURIDAD-Y-LIMITES.md) · [Política de fuentes](FUENTES.md) · [Estados](ESTADOS.md) · [Ética y comunidades](ETICA-Y-COMUNIDADES.md) · [Licencias](../LICENSING_AUDIT.md)</sub>

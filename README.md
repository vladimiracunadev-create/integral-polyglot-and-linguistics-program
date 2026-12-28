<div align="center">

# 🌍 Programa Integral de Poliglotismo y Lingüística

![Portada del programa](assets/portada.svg)

## **33 itinerarios · 208 bloques · 2.105 clases planificadas · 0 desarrolladas**

**Aprendizaje de lenguas humanas desde nivel cero hasta dominio profesional e investigación.**
No trata de lenguajes de programación.

[![Validación](https://github.com/vladimiracunadev-create/integral-polyglot-and-linguistics-program/actions/workflows/validate.yml/badge.svg)](https://github.com/vladimiracunadev-create/integral-polyglot-and-linguistics-program/actions/workflows/validate.yml)
[![versión](https://img.shields.io/badge/versión-0.1.0-e67e22?style=flat-square)](CHANGELOG.md) [![clases](https://img.shields.io/badge/clases%20planificadas-2105-1d4ed8?style=flat-square)](curriculum/INDEX.md) [![desarrolladas](https://img.shields.io/badge/desarrolladas-0-b91c1c?style=flat-square)](docs/ESTADOS.md) [![contenido](https://img.shields.io/badge/contenido-CC%20BY--SA%204.0-3fb950?style=flat-square)](LICENSE-CONTENT.md) [![código](https://img.shields.io/badge/código-MIT-0f766e?style=flat-square)](LICENSE)

[🏠 Inicio](README.md) · [👋 Empieza aquí](docs/EMPIEZA-AQUI.md) · [⚙️ Cómo funciona](docs/COMO-FUNCIONA.md) · [📋 Clases](curriculum/INDEX.md) · [🧭 Rutas](docs/RUTAS.md) · [📖 Docs](docs/README.md) · [📚 Glosario](docs/GLOSARIO.md) · [❓ FAQ](docs/PREGUNTAS-FRECUENTES.md)

[🌐 Visor en línea](https://vladimiracunadev-create.github.io/integral-polyglot-and-linguistics-program/)

</div>

---

> [!IMPORTANT]
> **Estado honesto de la versión 0.1.0:** el programa está **diseñado y catalogado, no desarrollado**. Existen el catálogo, las 2.105 fichas, la navegación, el visor y el validador. **No existe ninguna clase redactada**, ni audio, ni herramienta de estudio. Una ficha no es una clase terminada. Ver [Estados](docs/ESTADOS.md).

> [!NOTE]
> **Programa aprobado el 2026-12-28.** Piloto: `core-01` y el itinerario de Inglés. **Aún no se redacta ninguna clase:** primero se investiga el inglés y se aprueban sus títulos. Detalle: [Aprobación](docs/APROBACION.md). El [prompt maestro](PROMPT-MAESTRO.md) vigente es más amplio que el catálogo: ver el [cotejo](docs/ALCANCE-AMPLIADO.md).

## 🎯 Qué es

Un currículo para aprender y estudiar lenguas humanas: **33 lenguas** (europeas, asiáticas, africanas, indígenas de Chile, una lengua de señas y una clásica) más un **núcleo común** de lingüística, aprendizaje, traducción, investigación y tecnología. Cada lengua tiene su propio itinerario, adaptado a su escritura y a su realidad, sin copiar el currículo del inglés.

## 🧱 Cómo se arma

![Estructura del programa](assets/estructura.svg)

| Pieza | Qué es | Cantidad | Ejemplo |
|---|---|---:|---|
| **Programa** | Todo el repositorio | 1 | — |
| **Núcleo común** | Temas válidos para cualquier lengua | 10 bloques | `core-02` Fonética y fonología |
| **Itinerario** | El recorrido completo de **una** lengua | 33 | `en` Inglés |
| **Bloque** | Un nivel (en un itinerario) o un tema (en el núcleo), con su guía | 208 | `en-02` Inglés: Básico |
| **Clase** | Unidad de estudio; se numera desde 001 **dentro de su bloque** | 2.105 | `en-02-003` |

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
| Catálogo (CSV y JSON) | ✅ Existe | [2.105 fichas](catalog/curriculum.csv), [208 bloques](catalog/blocks.json), [33 lenguas](catalog/languages.json) |
| Fichas y guías de bloque | ✅ Existen (solo título y resultado esperado) | [Índice](curriculum/INDEX.md) |
| Navegación anterior / siguiente | ✅ Existe | En cada ficha y bloque |
| Visor offline | ✅ Existe (catálogo filtrable) | [`index.html`](https://vladimiracunadev-create.github.io/integral-polyglot-and-linguistics-program/) |
| Validador y CI | ✅ Existe | [`scripts/validate.py`](scripts/validate.py) |
| Clases desarrolladas (5.000 palabras, audio, ejercicios) | ❌ No existen | Esperan aprobación |
| Guías de bloque desarrolladas | ❌ No existen | Esperan aprobación |
| Lector, diccionario, SRS, ejercicios autocorregibles, portafolio, audio segmentado, tutor IA opcional | ❌ No implementados | [Herramientas](docs/HERRAMIENTAS.md) |
| Atlas con datos verificados | ❌ Solo nombres (85 lenguas registradas más 6 grupos) | [Atlas](docs/ATLAS.md) |
| Fuentes verificadas | ❌ Ninguna consultada | [Fuentes candidatas](docs/FUENTES.md) |
| Revisión por hablantes y especialistas | ❌ Pendiente | [Ética y comunidades](docs/ETICA-Y-COMUNIDADES.md) |

## 🗺️ Núcleo común

| Bloque | Tema | Clases | Guía |
|---|---|---:|---|
| `core-01` | **Fundamentos del aprendizaje** | 9 | [📘 Abrir](curriculum/core/core-01/README.md) |
| `core-02` | **Fonética y fonología** | 10 | [📘 Abrir](curriculum/core/core-02/README.md) |
| `core-03` | **Gramática y estructura** | 10 | [📘 Abrir](curriculum/core/core-03/README.md) |
| `core-04` | **Léxico y semántica** | 8 | [📘 Abrir](curriculum/core/core-04/README.md) |
| `core-05` | **Comunicación y discurso** | 10 | [📘 Abrir](curriculum/core/core-05/README.md) |
| `core-06` | **Escrituras y literacidad** | 8 | [📘 Abrir](curriculum/core/core-06/README.md) |
| `core-07` | **Lingüística histórica y sociolingüística** | 10 | [📘 Abrir](curriculum/core/core-07/README.md) |
| `core-08` | **Lingüística aplicada e investigación** | 14 | [📘 Abrir](curriculum/core/core-08/README.md) |
| `core-09` | **Tecnología para aprender** | 10 | [📘 Abrir](curriculum/core/core-09/README.md) |
| `core-10` | **Aplicaciones profesionales** | 10 | [📘 Abrir](curriculum/core/core-10/README.md) |

## 🌐 Itinerarios de lengua

| Código | Lengua | Familia | Escritura | Referencia | Bloques (Inicio → Dominio) | Clases |
|---|---|---|---|---|---|---:|
| `en` | **[Inglés](curriculum/en/README.md)** | indoeuropea/germánica | latina | A1–C2 | [1](curriculum/en/en-01/README.md) · [2](curriculum/en/en-02/README.md) · [3](curriculum/en/en-03/README.md) · [4](curriculum/en/en-04/README.md) · [5](curriculum/en/en-05/README.md) · [6](curriculum/en/en-06/README.md) | 60 |
| `es` | **[Español](curriculum/es/README.md)** | indoeuropea/romance | latina | A1–C2 | [1](curriculum/es/es-01/README.md) · [2](curriculum/es/es-02/README.md) · [3](curriculum/es/es-03/README.md) · [4](curriculum/es/es-04/README.md) · [5](curriculum/es/es-05/README.md) · [6](curriculum/es/es-06/README.md) | 60 |
| `pt` | **[Portugués](curriculum/pt/README.md)** | indoeuropea/romance | latina | A1–C2 | [1](curriculum/pt/pt-01/README.md) · [2](curriculum/pt/pt-02/README.md) · [3](curriculum/pt/pt-03/README.md) · [4](curriculum/pt/pt-04/README.md) · [5](curriculum/pt/pt-05/README.md) · [6](curriculum/pt/pt-06/README.md) | 60 |
| `fr` | **[Francés](curriculum/fr/README.md)** | indoeuropea/romance | latina | A1–C2 | [1](curriculum/fr/fr-01/README.md) · [2](curriculum/fr/fr-02/README.md) · [3](curriculum/fr/fr-03/README.md) · [4](curriculum/fr/fr-04/README.md) · [5](curriculum/fr/fr-05/README.md) · [6](curriculum/fr/fr-06/README.md) | 60 |
| `it` | **[Italiano](curriculum/it/README.md)** | indoeuropea/romance | latina | A1–C2 | [1](curriculum/it/it-01/README.md) · [2](curriculum/it/it-02/README.md) · [3](curriculum/it/it-03/README.md) · [4](curriculum/it/it-04/README.md) · [5](curriculum/it/it-05/README.md) · [6](curriculum/it/it-06/README.md) | 60 |
| `de` | **[Alemán](curriculum/de/README.md)** | indoeuropea/germánica | latina | A1–C2 | [1](curriculum/de/de-01/README.md) · [2](curriculum/de/de-02/README.md) · [3](curriculum/de/de-03/README.md) · [4](curriculum/de/de-04/README.md) · [5](curriculum/de/de-05/README.md) · [6](curriculum/de/de-06/README.md) | 60 |
| `nl` | **[Neerlandés](curriculum/nl/README.md)** | indoeuropea/germánica | latina | A1–C2 | [1](curriculum/nl/nl-01/README.md) · [2](curriculum/nl/nl-02/README.md) · [3](curriculum/nl/nl-03/README.md) · [4](curriculum/nl/nl-04/README.md) · [5](curriculum/nl/nl-05/README.md) · [6](curriculum/nl/nl-06/README.md) | 60 |
| `ca` | **[Catalán](curriculum/ca/README.md)** | indoeuropea/romance | latina | A1–C2 | [1](curriculum/ca/ca-01/README.md) · [2](curriculum/ca/ca-02/README.md) · [3](curriculum/ca/ca-03/README.md) · [4](curriculum/ca/ca-04/README.md) · [5](curriculum/ca/ca-05/README.md) · [6](curriculum/ca/ca-06/README.md) | 60 |
| `ro` | **[Rumano](curriculum/ro/README.md)** | indoeuropea/romance | latina | A1–C2 | [1](curriculum/ro/ro-01/README.md) · [2](curriculum/ro/ro-02/README.md) · [3](curriculum/ro/ro-03/README.md) · [4](curriculum/ro/ro-04/README.md) · [5](curriculum/ro/ro-05/README.md) · [6](curriculum/ro/ro-06/README.md) | 60 |
| `sv` | **[Sueco](curriculum/sv/README.md)** | indoeuropea/germánica | latina | A1–C2 | [1](curriculum/sv/sv-01/README.md) · [2](curriculum/sv/sv-02/README.md) · [3](curriculum/sv/sv-03/README.md) · [4](curriculum/sv/sv-04/README.md) · [5](curriculum/sv/sv-05/README.md) · [6](curriculum/sv/sv-06/README.md) | 60 |
| `ru` | **[Ruso](curriculum/ru/README.md)** | indoeuropea/eslava | cirílica | A1–C2 | [1](curriculum/ru/ru-01/README.md) · [2](curriculum/ru/ru-02/README.md) · [3](curriculum/ru/ru-03/README.md) · [4](curriculum/ru/ru-04/README.md) · [5](curriculum/ru/ru-05/README.md) · [6](curriculum/ru/ru-06/README.md) | 62 |
| `uk` | **[Ucraniano](curriculum/uk/README.md)** | indoeuropea/eslava | cirílica | A1–C2 | [1](curriculum/uk/uk-01/README.md) · [2](curriculum/uk/uk-02/README.md) · [3](curriculum/uk/uk-03/README.md) · [4](curriculum/uk/uk-04/README.md) · [5](curriculum/uk/uk-05/README.md) · [6](curriculum/uk/uk-06/README.md) | 62 |
| `pl` | **[Polaco](curriculum/pl/README.md)** | indoeuropea/eslava | latina | A1–C2 | [1](curriculum/pl/pl-01/README.md) · [2](curriculum/pl/pl-02/README.md) · [3](curriculum/pl/pl-03/README.md) · [4](curriculum/pl/pl-04/README.md) · [5](curriculum/pl/pl-05/README.md) · [6](curriculum/pl/pl-06/README.md) | 60 |
| `el` | **[Griego moderno](curriculum/el/README.md)** | indoeuropea/helénica | griega | A1–C2 | [1](curriculum/el/el-01/README.md) · [2](curriculum/el/el-02/README.md) · [3](curriculum/el/el-03/README.md) · [4](curriculum/el/el-04/README.md) · [5](curriculum/el/el-05/README.md) · [6](curriculum/el/el-06/README.md) | 62 |
| `tr` | **[Turco](curriculum/tr/README.md)** | túrquica | latina | A1–C2 | [1](curriculum/tr/tr-01/README.md) · [2](curriculum/tr/tr-02/README.md) · [3](curriculum/tr/tr-03/README.md) · [4](curriculum/tr/tr-04/README.md) · [5](curriculum/tr/tr-05/README.md) · [6](curriculum/tr/tr-06/README.md) | 60 |
| `ar` | **[Árabe estándar moderno](curriculum/ar/README.md)** | afroasiática/semítica | árabe | progresión propia | [1](curriculum/ar/ar-01/README.md) · [2](curriculum/ar/ar-02/README.md) · [3](curriculum/ar/ar-03/README.md) · [4](curriculum/ar/ar-04/README.md) · [5](curriculum/ar/ar-05/README.md) · [6](curriculum/ar/ar-06/README.md) | 62 |
| `he` | **[Hebreo moderno](curriculum/he/README.md)** | afroasiática/semítica | hebrea | progresión propia | [1](curriculum/he/he-01/README.md) · [2](curriculum/he/he-02/README.md) · [3](curriculum/he/he-03/README.md) · [4](curriculum/he/he-04/README.md) · [5](curriculum/he/he-05/README.md) · [6](curriculum/he/he-06/README.md) | 62 |
| `fa` | **[Persa](curriculum/fa/README.md)** | indoeuropea/irania | persoárabe | progresión propia | [1](curriculum/fa/fa-01/README.md) · [2](curriculum/fa/fa-02/README.md) · [3](curriculum/fa/fa-03/README.md) · [4](curriculum/fa/fa-04/README.md) · [5](curriculum/fa/fa-05/README.md) · [6](curriculum/fa/fa-06/README.md) | 62 |
| `hi` | **[Hindi](curriculum/hi/README.md)** | indoeuropea/indoaria | devanagari | progresión propia | [1](curriculum/hi/hi-01/README.md) · [2](curriculum/hi/hi-02/README.md) · [3](curriculum/hi/hi-03/README.md) · [4](curriculum/hi/hi-04/README.md) · [5](curriculum/hi/hi-05/README.md) · [6](curriculum/hi/hi-06/README.md) | 62 |
| `bn` | **[Bengalí](curriculum/bn/README.md)** | indoeuropea/indoaria | bengalí | progresión propia | [1](curriculum/bn/bn-01/README.md) · [2](curriculum/bn/bn-02/README.md) · [3](curriculum/bn/bn-03/README.md) · [4](curriculum/bn/bn-04/README.md) · [5](curriculum/bn/bn-05/README.md) · [6](curriculum/bn/bn-06/README.md) | 62 |
| `zh` | **[Mandarín](curriculum/zh/README.md)** | sinotibetana | hanzi | progresión propia | [1](curriculum/zh/zh-01/README.md) · [2](curriculum/zh/zh-02/README.md) · [3](curriculum/zh/zh-03/README.md) · [4](curriculum/zh/zh-04/README.md) · [5](curriculum/zh/zh-05/README.md) · [6](curriculum/zh/zh-06/README.md) | 62 |
| `ja` | **[Japonés](curriculum/ja/README.md)** | japónica | kana y kanji | progresión propia | [1](curriculum/ja/ja-01/README.md) · [2](curriculum/ja/ja-02/README.md) · [3](curriculum/ja/ja-03/README.md) · [4](curriculum/ja/ja-04/README.md) · [5](curriculum/ja/ja-05/README.md) · [6](curriculum/ja/ja-06/README.md) | 62 |
| `ko` | **[Coreano](curriculum/ko/README.md)** | coreánica | hangul | progresión propia | [1](curriculum/ko/ko-01/README.md) · [2](curriculum/ko/ko-02/README.md) · [3](curriculum/ko/ko-03/README.md) · [4](curriculum/ko/ko-04/README.md) · [5](curriculum/ko/ko-05/README.md) · [6](curriculum/ko/ko-06/README.md) | 62 |
| `vi` | **[Vietnamita](curriculum/vi/README.md)** | austroasiática | latina | progresión propia | [1](curriculum/vi/vi-01/README.md) · [2](curriculum/vi/vi-02/README.md) · [3](curriculum/vi/vi-03/README.md) · [4](curriculum/vi/vi-04/README.md) · [5](curriculum/vi/vi-05/README.md) · [6](curriculum/vi/vi-06/README.md) | 60 |
| `th` | **[Tailandés](curriculum/th/README.md)** | kra-dai | tailandesa | progresión propia | [1](curriculum/th/th-01/README.md) · [2](curriculum/th/th-02/README.md) · [3](curriculum/th/th-03/README.md) · [4](curriculum/th/th-04/README.md) · [5](curriculum/th/th-05/README.md) · [6](curriculum/th/th-06/README.md) | 62 |
| `id` | **[Indonesio](curriculum/id/README.md)** | austronesia | latina | progresión propia | [1](curriculum/id/id-01/README.md) · [2](curriculum/id/id-02/README.md) · [3](curriculum/id/id-03/README.md) · [4](curriculum/id/id-04/README.md) · [5](curriculum/id/id-05/README.md) · [6](curriculum/id/id-06/README.md) | 60 |
| `sw` | **[Suajili](curriculum/sw/README.md)** | níger-congo/bantú | latina | progresión propia | [1](curriculum/sw/sw-01/README.md) · [2](curriculum/sw/sw-02/README.md) · [3](curriculum/sw/sw-03/README.md) · [4](curriculum/sw/sw-04/README.md) · [5](curriculum/sw/sw-05/README.md) · [6](curriculum/sw/sw-06/README.md) | 60 |
| `arn` | **[Mapudungun](curriculum/arn/README.md)** | aislada (clasificación habitual) | grafemarios diversos | contextual y comunitaria | [1](curriculum/arn/arn-01/README.md) · [2](curriculum/arn/arn-02/README.md) · [3](curriculum/arn/arn-03/README.md) · [4](curriculum/arn/arn-04/README.md) · [5](curriculum/arn/arn-05/README.md) · [6](curriculum/arn/arn-06/README.md) | 60 |
| `ay` | **[Aimara](curriculum/ay/README.md)** | aimara | latina | contextual y comunitaria | [1](curriculum/ay/ay-01/README.md) · [2](curriculum/ay/ay-02/README.md) · [3](curriculum/ay/ay-03/README.md) · [4](curriculum/ay/ay-04/README.md) · [5](curriculum/ay/ay-05/README.md) · [6](curriculum/ay/ay-06/README.md) | 60 |
| `qu` | **[Quechua](curriculum/qu/README.md)** | quechua | latina (variedades) | contextual y comunitaria | [1](curriculum/qu/qu-01/README.md) · [2](curriculum/qu/qu-02/README.md) · [3](curriculum/qu/qu-03/README.md) · [4](curriculum/qu/qu-04/README.md) · [5](curriculum/qu/qu-05/README.md) · [6](curriculum/qu/qu-06/README.md) | 60 |
| `rap` | **[Rapa Nui](curriculum/rap/README.md)** | austronesia/polinesia | latina | contextual y comunitaria | [1](curriculum/rap/rap-01/README.md) · [2](curriculum/rap/rap-02/README.md) · [3](curriculum/rap/rap-03/README.md) · [4](curriculum/rap/rap-04/README.md) · [5](curriculum/rap/rap-05/README.md) · [6](curriculum/rap/rap-06/README.md) | 60 |
| `csg` | **[Lengua de Señas Chilena](curriculum/csg/README.md)** | lengua de señas | visogestual | contextual y comunitaria | [1](curriculum/csg/csg-01/README.md) · [2](curriculum/csg/csg-02/README.md) · [3](curriculum/csg/csg-03/README.md) · [4](curriculum/csg/csg-04/README.md) · [5](curriculum/csg/csg-05/README.md) · [6](curriculum/csg/csg-06/README.md) | 60 |
| `la` | **[Latín](curriculum/la/README.md)** | indoeuropea/itálica | latina | lectura histórica | [1](curriculum/la/la-01/README.md) · [2](curriculum/la/la-02/README.md) · [3](curriculum/la/la-03/README.md) · [4](curriculum/la/la-04/README.md) · [5](curriculum/la/la-05/README.md) · [6](curriculum/la/la-06/README.md) | 62 |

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

[![GitHub stars](https://img.shields.io/github/stars/vladimiracunadev-create/integral-polyglot-and-linguistics-program?style=social)](https://github.com/vladimiracunadev-create/integral-polyglot-and-linguistics-program/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/vladimiracunadev-create/integral-polyglot-and-linguistics-program?style=social)](https://github.com/vladimiracunadev-create/integral-polyglot-and-linguistics-program/network/members)
[![Follow](https://img.shields.io/github/followers/vladimiracunadev-create?style=social&label=Follow)](https://github.com/vladimiracunadev-create)

<sub>Material educativo en preparación: no sustituye docencia, certificación oficial ni acreditación profesional.</sub>

Hecho con 🌍 y ☕ por [Vladimir Acuña](https://github.com/vladimiracunadev-create)

</div>

<!-- cabecera:inicio -->
<div align="center">

# Arquitectura del repositorio

**Programa Integral de Poliglotismo y Lingüística · 33 itinerarios · 208 bloques · 2.105 clases planificadas**

[![versión](https://img.shields.io/badge/versión-0.1.0-e67e22?style=flat-square)](../CHANGELOG.md) [![clases](https://img.shields.io/badge/clases%20planificadas-2105-1d4ed8?style=flat-square)](../curriculum/INDEX.md) [![desarrolladas](https://img.shields.io/badge/desarrolladas-0-b91c1c?style=flat-square)](ESTADOS.md) [![contenido](https://img.shields.io/badge/contenido-CC%20BY--SA%204.0-3fb950?style=flat-square)](../LICENSE-CONTENT.md) [![código](https://img.shields.io/badge/código-MIT-0f766e?style=flat-square)](../LICENSE)

[🏠 Inicio](../README.md) · [👋 Empieza aquí](EMPIEZA-AQUI.md) · [⚙️ Cómo funciona](COMO-FUNCIONA.md) · [📋 Clases](../curriculum/INDEX.md) · [🧭 Rutas](RUTAS.md) · [📖 Docs](README.md) · [📚 Glosario](GLOSARIO.md) · [❓ FAQ](PREGUNTAS-FRECUENTES.md)

</div>

---
<!-- cabecera:fin -->

![Arquitectura del repositorio](../assets/docs/arquitectura.svg)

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

---

<sub>Material educativo en preparación: ninguna clase está desarrollada ni validada aún. No reemplaza docencia, certificación oficial ni acreditación profesional. [Seguridad y límites](SEGURIDAD-Y-LIMITES.md) · [Política de fuentes](FUENTES.md) · [Estados](ESTADOS.md) · [Ética y comunidades](ETICA-Y-COMUNIDADES.md) · [Licencias](../LICENSING_AUDIT.md)</sub>

<!-- cabecera:inicio -->
<div align="center">

# Validación

**Programa Integral de Poliglotismo y Lingüística · 33 itinerarios · 208 bloques · 2.105 clases planificadas**

[![versión](https://img.shields.io/badge/versión-0.1.0-e67e22?style=flat-square)](../CHANGELOG.md) [![clases](https://img.shields.io/badge/clases%20planificadas-2105-1d4ed8?style=flat-square)](../curriculum/INDEX.md) [![desarrolladas](https://img.shields.io/badge/desarrolladas-0-b91c1c?style=flat-square)](ESTADOS.md) [![contenido](https://img.shields.io/badge/contenido-CC%20BY--SA%204.0-3fb950?style=flat-square)](../LICENSE-CONTENT.md) [![código](https://img.shields.io/badge/código-MIT-0f766e?style=flat-square)](../LICENSE)

[🏠 Inicio](../README.md) · [👋 Empieza aquí](EMPIEZA-AQUI.md) · [⚙️ Cómo funciona](COMO-FUNCIONA.md) · [📋 Clases](../curriculum/INDEX.md) · [🧭 Rutas](RUTAS.md) · [📖 Docs](README.md) · [📚 Glosario](GLOSARIO.md) · [❓ FAQ](PREGUNTAS-FRECUENTES.md)

</div>

---
<!-- cabecera:fin -->

![Validación](../assets/docs/validacion.svg)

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

---

<sub>Material educativo en preparación: ninguna clase está desarrollada ni validada aún. No reemplaza docencia, certificación oficial ni acreditación profesional. [Seguridad y límites](SEGURIDAD-Y-LIMITES.md) · [Política de fuentes](FUENTES.md) · [Estados](ESTADOS.md) · [Ética y comunidades](ETICA-Y-COMUNIDADES.md) · [Licencias](../LICENSING_AUDIT.md)</sub>

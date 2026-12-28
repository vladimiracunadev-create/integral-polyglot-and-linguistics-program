<!-- cabecera:inicio -->
<div align="center">

# Instalación y uso local

**Programa Integral de Poliglotismo y Lingüística · 33 itinerarios · 208 bloques · 2.105 clases planificadas**

[![versión](https://img.shields.io/badge/versión-0.1.0-e67e22?style=flat-square)](CHANGELOG.md) [![clases](https://img.shields.io/badge/clases%20planificadas-2105-1d4ed8?style=flat-square)](curriculum/INDEX.md) [![desarrolladas](https://img.shields.io/badge/desarrolladas-0-b91c1c?style=flat-square)](docs/ESTADOS.md) [![contenido](https://img.shields.io/badge/contenido-CC%20BY--SA%204.0-3fb950?style=flat-square)](LICENSE-CONTENT.md) [![código](https://img.shields.io/badge/código-MIT-0f766e?style=flat-square)](LICENSE)

[🏠 Inicio](README.md) · [👋 Empieza aquí](docs/EMPIEZA-AQUI.md) · [⚙️ Cómo funciona](docs/COMO-FUNCIONA.md) · [📋 Clases](curriculum/INDEX.md) · [🧭 Rutas](docs/RUTAS.md) · [📖 Docs](docs/README.md) · [📚 Glosario](docs/GLOSARIO.md) · [❓ FAQ](docs/PREGUNTAS-FRECUENTES.md)

</div>

---
<!-- cabecera:fin -->

![Instalación y uso local](assets/docs/install.svg)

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

---

<sub>Material educativo en preparación: ninguna clase está desarrollada ni validada aún. No reemplaza docencia, certificación oficial ni acreditación profesional. [Seguridad y límites](docs/SEGURIDAD-Y-LIMITES.md) · [Política de fuentes](docs/FUENTES.md) · [Estados](docs/ESTADOS.md) · [Ética y comunidades](docs/ETICA-Y-COMUNIDADES.md) · [Licencias](LICENSING_AUDIT.md)</sub>

<!-- cabecera:inicio -->
<div align="center">

# Cómo funciona

**Programa Integral de Poliglotismo y Lingüística · 33 itinerarios · 208 bloques · 2.105 clases planificadas**

[![versión](https://img.shields.io/badge/versión-0.1.0-e67e22?style=flat-square)](../CHANGELOG.md) [![clases](https://img.shields.io/badge/clases%20planificadas-2105-1d4ed8?style=flat-square)](../curriculum/INDEX.md) [![desarrolladas](https://img.shields.io/badge/desarrolladas-0-b91c1c?style=flat-square)](ESTADOS.md) [![contenido](https://img.shields.io/badge/contenido-CC%20BY--SA%204.0-3fb950?style=flat-square)](../LICENSE-CONTENT.md) [![código](https://img.shields.io/badge/código-MIT-0f766e?style=flat-square)](../LICENSE)

[🏠 Inicio](../README.md) · [👋 Empieza aquí](EMPIEZA-AQUI.md) · [⚙️ Cómo funciona](COMO-FUNCIONA.md) · [📋 Clases](../curriculum/INDEX.md) · [🧭 Rutas](RUTAS.md) · [📖 Docs](README.md) · [📚 Glosario](GLOSARIO.md) · [❓ FAQ](PREGUNTAS-FRECUENTES.md)

</div>

---
<!-- cabecera:fin -->

![Cómo funciona](../assets/flujo-clase.svg)

Esta página responde, sin ambigüedad: **cómo se arma el programa**, **cómo se procesa una clase** y **cómo se produce y se publica**.

## 1. Cómo se arma

![Estructura](../assets/estructura.svg)

- El programa tiene **10 bloques de núcleo común** y **33 itinerarios de lengua**, cada uno con **6 bloques** (Inicio, Básico, Intermedio, Intermedio avanzado, Avanzado, Dominio).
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

---

<sub>Material educativo en preparación: ninguna clase está desarrollada ni validada aún. No reemplaza docencia, certificación oficial ni acreditación profesional. [Seguridad y límites](SEGURIDAD-Y-LIMITES.md) · [Política de fuentes](FUENTES.md) · [Estados](ESTADOS.md) · [Ética y comunidades](ETICA-Y-COMUNIDADES.md) · [Licencias](../LICENSING_AUDIT.md)</sub>

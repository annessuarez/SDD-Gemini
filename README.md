# SDD-Gemini — Orquestador de módulos de Odoo 20 para Antigravity CLI

Herramienta de **Spec-Driven Development** para [Antigravity CLI](https://antigravity.google/docs/getting-started?tab=cli),
la sucesora de Gemini CLI. Lee el enunciado y los apuntes de una práctica, te pregunta todo lo necesario y
genera un **módulo de Odoo 20** con los documentos de entrega.

> **Solo usa lo que hay en `entrada/`.** Si el enunciado pide algo que los apuntes no explican, te enseña
> lo que propone añadir de fuera y no lo usa hasta que lo apruebes.

## Requisitos

- Antigravity CLI (`agy`). En Windows (PowerShell):
  ```powershell
  irm https://antigravity.google/cli/install.ps1 | iex
  ```
- Python 3.8 o superior (sin librerías extra)

## Cómo se usa

1. Clona el repositorio:
   ```bash
   git clone https://github.com/annessuarez/SDD-Gemini.git
   cd SDD-Gemini
   ```
2. Copia en `entrada/`:
   - `enunciado.docx`: qué hay que hacer. Obligatorio.
   - `apuntes.docx`: cómo se ha explicado en clase. Obligatorio.
   - `documentacion.txt`: el formato de Odoo 20. Opcional.
   - Cualquier material extra: PDF, PNG, JPG, DOCX, TXT…
3. Abre `agy` en la carpeta y escribe **`/start`**.
4. Responde a las preguntas de cada ronda y confirma la especificación.
5. Recoge el resultado en `resultado/`.

## Qué hace `/start`

| Fase | Qué pasa |
|---|---|
| 1. Leer | El subagente `lector-entrada` lee todo y crea una **matriz de cobertura**: qué requisitos del enunciado explican los apuntes y cuáles son **huecos** |
| 2. Preguntas | Rondas de preguntas: identidad del módulo, dudas, conflictos, **huecos** (con la propuesta exacta marcada como [EXTERNO]), modelo de datos, seguridad, datos y entregables |
| 3. Especificación | `specs/spec.md` con el origen de cada decisión y la tabla de **información externa aprobada**. Tienes que confirmarla |
| 4. Generación | El subagente `generador-odoo` escribe el módulo usando solo las fuentes permitidas |
| 5. Revisión | El subagente `revisor-odoo` comprueba cobertura, validez y **procedencia**. Lo que no tenga origen te lo pregunta |
| 6. Entrega | Zip e instrucciones de instalación |

## Estructura

```
SDD-Gemini/
├── AGENTS.md                    # reglas que lee Antigravity en cada sesión
├── .agents/
│   ├── skills/start/SKILL.md    # /start (orquestador)
│   └── agents/                  # lector-entrada, generador-odoo, revisor-odoo
├── entrada/                     # tus ficheros (no se suben al repositorio)
├── specs/                       # contexto.md y spec.md
├── resultado/                   # módulo y documentos generados
└── scripts/                     # extraer_docx, validar_modulo, empaquetar
```

## Scripts

| Script | Uso |
|---|---|
| `scripts/listar_entrada.py` | `python scripts/listar_entrada.py` (identifica enunciado, apuntes y documentación) |
| `scripts/extraer_docx.py` | `python scripts/extraer_docx.py fichero.docx [--imagenes carpeta]` |
| `scripts/validar_modulo.py` | `python scripts/validar_modulo.py resultado/modulo --odoo 20` |
| `scripts/empaquetar.py` | `python scripts/empaquetar.py resultado/modulo resultado/Nombre.zip` |

Si cambias la skill o los subagentes con `agy` abierto, recárgalos con `/skills reload`.

Durante `/start`, `agy` te pedirá permiso para ejecutar los scripts de `scripts/` (`python scripts/...`) y para escribir en `specs/` y `resultado/`. Acéptalo: los subagentes los necesitan.

> ⚠️ El código generado hay que **probarlo en Odoo** y entenderlo: en la defensa tendrás que explicarlo.

# SDD-Gemini — Orquestador para módulos de Odoo 20 (Antigravity CLI)

Herramienta de **desarrollo guiado por especificaciones (SDD)** para Antigravity CLI (`agy`).
Convierte el material de una práctica, que el usuario deja en `entrada/`, en un **módulo de Odoo 20**
con los documentos de entrega que pida el enunciado. Antes de generar nada, valida cada decisión con el usuario.

## Punto de entrada

**`/start`** ([.agents/skills/start/SKILL.md](.agents/skills/start/SKILL.md)) es el orquestador.
Delega en los subagentes de `.agents/agents/`:

| Subagente | Fase | Produce |
|---|---|---|
| `lector-entrada` | 1. Leer | `specs/contexto.md` |
| *(orquestador + usuario)* | 2-3. Preguntar y acordar | `specs/spec.md` |
| `generador-odoo` | 4. Generar | `resultado/` |
| `revisor-odoo` | 5. Revisar | Veredicto |

## Ficheros de entrada (`entrada/`)

| Fichero | Rol | Obligatorio |
|---|---|---|
| `enunciado.docx` | **Qué** hay que construir | Sí |
| `apuntes.docx` | **Cómo** se hace en clase | Sí |
| `documentacion.txt` | Formato técnico de Odoo 20 | No (si está, se usa) |
| Cualquier otro (pdf, png, jpg, docx, txt...) | Material de apoyo | No |

Los nombres se reconocen sin distinguir mayúsculas ni tildes.

## REGLA PRINCIPAL: solo información de `entrada/`

1. Todo lo que se genera tiene que salir de **`entrada/`** o de una **respuesta del usuario**.
2. Si el enunciado pide algo que **no aparece en los apuntes** (ni en la documentación ni en el material de apoyo),
   eso es un **hueco**. **Antes** de usar información de fuera (tu conocimiento de Odoo, Python, ejemplos de
   internet...), pregunta al usuario cómo quiere cubrirlo y enséñale exactamente lo que propones añadir.
3. La información de fuera que el usuario aprueba se apunta en la tabla **«Información externa aprobada»**
   de `specs/spec.md`. **No se puede usar nada de fuera que no esté en esa tabla.**
4. No busques en internet salvo que el usuario lo pida expresamente para un hueco concreto.

## Otras reglas

- Habla siempre en **español**.
- **El usuario valida todo**: ninguna decisión que afecte al código se toma sin preguntarle.
- Las preguntas se hacen **en el chat, por rondas**: preguntas numeradas, opciones con letras y la
  recomendada marcada. Después **para y espera** la respuesta. Nunca contestes por el usuario.
- `entrada/` es de **solo lectura**.
- Los subagentes no hablan con el usuario: todas las preguntas las hace el orquestador.
- Antes de dar el módulo por terminado, `python scripts/validar_modulo.py resultado/<modulo> --odoo 20`
  tiene que salir sin errores.

## Carpetas

| Carpeta | Contenido |
|---|---|
| `entrada/` | Ficheros del usuario (no se suben al repositorio) |
| `specs/` | `contexto.md` (lo leído) y `spec.md` (lo acordado) |
| `resultado/` | Módulo generado, documentos de entrega y zip |
| `.agents/skills/start/` | Orquestador `/start` |
| `.agents/agents/` | Subagentes |
| `scripts/` | `extraer_docx.py`, `validar_modulo.py`, `empaquetar.py` |
| `vscode-sdd/` | Extensión de VS Code (barra lateral). Lee `specs/estado.json`, que escribe `/start` |

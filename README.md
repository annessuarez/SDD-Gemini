# SDD-Gemini — Orquestador de módulos de Odoo 20 para Antigravity CLI

Herramienta de **Spec-Driven Development** para [Antigravity CLI](https://antigravity.google/docs/getting-started?tab=cli),
la sucesora de Gemini CLI. Lee el enunciado y los apuntes de una práctica, te pregunta todo lo necesario y
genera un **módulo de Odoo 20** con los documentos de entrega.

> **Solo usa lo que hay en `entrada/`.** Si el enunciado pide algo que los apuntes no explican, te enseña
> lo que propone añadir de fuera y no lo usa hasta que lo apruebes.

## Guía rápida para empezar (usuario nuevo)

Los comandos son para **Windows (PowerShell)**. Solo hay que hacer los pasos 1 a 3 la primera vez.

### 1. Instala lo necesario

- **Python 3.8 o superior.** Para comprobar si ya lo tienes:
  ```powershell
  python --version
  ```
  Si no lo reconoce, instálalo desde [python.org](https://www.python.org/downloads/) y marca **«Add python.exe to PATH»** durante la instalación.
- **Git.** Para comprobarlo: `git --version`. Si no lo tienes, instálalo desde [git-scm.com](https://git-scm.com/download/win).
- **Antigravity CLI (`agy`):**
  ```powershell
  irm https://antigravity.google/cli/install.ps1 | iex
  ```

> ⚠️ **Cierra la ventana de PowerShell y abre una nueva** después de instalar. Si no, aparecerá
> *«agy : El término 'agy' no se reconoce…»*, porque la ventana antigua todavía no ve la instalación.

### 2. Descarga el repositorio

```powershell
git clone https://github.com/annessuarez/SDD-Gemini.git
```
```powershell
cd SDD-Gemini
```

(También puedes descargarlo como ZIP desde GitHub, botón **Code → Download ZIP**, y descomprimirlo.)

### 3. Inicia sesión en Antigravity

```powershell
agy
```

La primera vez te pedirá **iniciar sesión con tu cuenta de Google** en el navegador. Cuando termines,
verás el logotipo de Antigravity con tu cuenta y la carpeta del proyecto. Si aparece un aviso amarillo
(novedades, modelos nuevos…), ciérralo con **`Esc`**.

### 4. Prepara la práctica

Copia tus ficheros en la carpeta **`entrada/`**:

| Fichero | ¿Obligatorio? | Para qué |
|---|---|---|
| `enunciado.docx` | Sí | Qué hay que hacer |
| `apuntes.docx` | Sí | Cómo se ha explicado en clase |
| `documentacion.txt` | No | Formato técnico de Odoo 20 |
| Cualquier otro (PDF, PNG, JPG, DOCX, TXT…) | No | Material de apoyo: capturas, diagramas, ejemplos |

Los nombres pueden ir en mayúsculas o con tilde (`Enunciado.docx`, `documentación.txt`).
Estos ficheros **no se suben a GitHub**.

### 5. Lanza el orquestador

Abre `agy` en la carpeta del repositorio, escribe **`/start`** y pulsa Enter.

Abajo a la derecha se ve el modo de trabajo; con **`Shift+Tab`** se cambia. Usa **`auto`**: aprueba solo las ediciones y los
comandos seguros. Si te pide permiso para ejecutar `python scripts/...` o para escribir en `specs/` o `resultado/`,
**acéptalo**: el orquestador lo necesita.

### 5 bis. (Opcional) Usarlo desde VS Code con la barra lateral

En `vscode-sdd/` hay una extensión de VS Code que muestra las fases y convierte cada ronda de preguntas en
un formulario. Para instalarla (necesitas [Node.js](https://nodejs.org)):

```powershell
cd vscode-sdd
npm install
npm run package
code --install-extension sdd-odoo-0.1.0.vsix
```

Abre la carpeta del repositorio en VS Code, pulsa el icono **SDD Odoo 20** de la barra de actividad y usa
**▶ Iniciar /start**. Cuando agy pregunte, marca las opciones en el panel y pulsa **Enviar ronda**.

### 6. Responde a las preguntas

El orquestador te hará preguntas **por rondas**, y en cada una se para a esperar tu respuesta.
Contesta con el número de la pregunta y la letra de la opción:

```
1a, 2b, 3: quiero que la referencia se genere automáticamente
```

- La opción **(Recomendado)** es la que sale de tus apuntes.
- Lo marcado como **[EXTERNO]** es información que **no está en tus ficheros**. Léelo bien antes de aprobarlo:
  si no lo apruebas, no se usa.
- Al final te enseñará la especificación completa (`specs/spec.md`). **No se genera código hasta que la confirmes.**

### 7. Recoge el resultado

Todo queda en **`resultado/`**: el módulo, los documentos que hayas pedido y el zip.
Después:
1. Copia la carpeta del módulo a los addons de tu Odoo 20 y reinicia Odoo.
2. Activa el modo desarrollador y actualiza la lista de aplicaciones.
3. Instala el módulo y haz las pruebas del enunciado.
4. Rellena la columna «Resultado obtenido» de `PRUEBAS.md`.

### ¿Algo no funciona?

| Problema | Solución |
|---|---|
| `agy` no se reconoce | Cierra PowerShell y abre una ventana nueva. Si sigue igual, vuelve a ejecutar el instalador |
| `python` no se reconoce | Reinstala Python marcando «Add python.exe to PATH» y abre una ventana nueva |
| `/start` no aparece al escribir `/` | Comprueba que estás dentro de la carpeta `SDD-Gemini` y escribe `/skills reload` |
| Dice que falta `enunciado.docx` o `apuntes.docx` | Revisa que estén directamente en `entrada/` y que sean `.docx` |
| Quiero empezar de cero | Vacía `specs/` y `resultado/` (deja los `.gitkeep`) y vuelve a lanzar `/start` |
| Quiero cambiar alguna respuesta | Lanza `/start` otra vez y elige «cambiar algunas respuestas» |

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
└── scripts/                     # listar_entrada, extraer_docx, validar_modulo, empaquetar
```

## Scripts

| Script | Uso |
|---|---|
| `scripts/listar_entrada.py` | `python scripts/listar_entrada.py` (identifica enunciado, apuntes y documentación) |
| `scripts/extraer_docx.py` | `python scripts/extraer_docx.py fichero.docx [--imagenes carpeta]` |
| `scripts/validar_modulo.py` | `python scripts/validar_modulo.py resultado/modulo --odoo 20` |
| `scripts/empaquetar.py` | `python scripts/empaquetar.py resultado/modulo resultado/Nombre.zip` |

Si cambias la skill o los subagentes con `agy` abierto, recárgalos con `/skills reload`.

> ⚠️ El código generado hay que **probarlo en Odoo** y entenderlo: en la defensa tendrás que explicarlo.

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

### 5. Elige cómo usarlo

Puedes usarlo de dos formas. Las dos hacen lo mismo: lo único que cambia es cómo lanzas `/start` y cómo contestas.

| | Sin interfaz (terminal) | Con interfaz (VS Code) |
|---|---|---|
| Dónde | PowerShell o cualquier terminal | Barra lateral de VS Code |
| Lanzar `/start` | Lo escribes tú en `agy` | Botón **▶ Iniciar /start** |
| Contestar preguntas | Escribes `1a, 2b, 3: texto` | Marcas opciones en tarjetas y pulsas **Enviar ronda** |
| Ver en qué fase va | Lo dice el chat | Pasos 1-6 en la parte de arriba del panel |
| Validar el módulo | `python scripts/validar_modulo.py ...` | Botón **✓ Validar módulo** |
| Necesita además | Nada | VS Code y [Node.js](https://nodejs.org) (solo para instalar la extensión) |

En los dos casos, abajo a la derecha de `agy` se ve el modo de trabajo; con **`Shift+Tab`** se cambia. Usa
**`auto`**: aprueba solo las ediciones y los comandos seguros. Si te pide permiso para ejecutar `python scripts/...`
o para escribir en `specs/` o `resultado/`, **acéptalo**: el orquestador lo necesita.

#### Opción A — Sin interfaz (terminal)

1. Abre PowerShell en la carpeta del repositorio y ejecuta:
   ```powershell
   agy
   ```
2. Escribe **`/start`** y pulsa Enter.
3. El orquestador te hará preguntas **por rondas**, y en cada una se para a esperar tu respuesta.
   Contesta con el número de la pregunta y la letra de la opción, todo en una línea:
   ```
   1a, 2b, 3: quiero que la referencia se genere automáticamente
   ```
   Si ninguna opción te sirve, escribe el número, dos puntos y tu respuesta (como el `3` del ejemplo).

#### Opción B — Con interfaz (VS Code)

**Instalar la extensión (solo la primera vez).** Necesitas [Node.js](https://nodejs.org) y tener el comando `code`
(viene con VS Code). Desde la carpeta del repositorio:

```powershell
cd vscode-sdd
```
```powershell
npm install
```
```powershell
npm run package
```
```powershell
code --install-extension sdd-odoo-0.1.0.vsix
```
```powershell
cd ..
```

Si VS Code estaba abierto, recarga la ventana: **`Ctrl+Shift+P` → Developer: Reload Window**.

**Usarla.**

1. Abre la carpeta `SDD-Gemini` en VS Code (**Archivo → Abrir carpeta**).
2. En la barra de actividad de la izquierda pulsa el icono **SDD Odoo 20**. Verás:
   - **Los pasos** Leer → Preguntas → Spec → Generar → Revisar → Entrega, con la fase actual resaltada.
   - Un **aviso** si falta `enunciado.docx` o `apuntes.docx` en `entrada/`.
   - Los botones **▶ Iniciar /start** y **✓ Validar módulo**.
   - La **ronda de preguntas** pendiente, si la hay.
3. Pulsa **▶ Iniciar /start**. Se abre una terminal llamada **«SDD · agy»**, arranca `agy` y, a los pocos
   segundos, escribe `/start` por ti. Deja esa terminal abierta: es por donde el panel le manda tus respuestas.
4. Cuando el orquestador pregunte, la ronda aparece en el panel como **tarjetas**:
   - Pulsa la opción que quieras en cada pregunta. **«Marcar recomendadas»** marca de golpe las recomendadas.
   - En **«Otra»** puedes escribir tu propia respuesta.
   - Abajo ves cómo queda la respuesta (`1a, 2b…`). Pulsa **Enviar ronda →** y se escribe en la terminal de `agy`.
   - Si te equivocas, pulsa **«Volver a responder esta ronda»** o escribe la corrección directamente en la terminal.
5. Cuando haya un módulo en `resultado/`, pulsa **✓ Validar módulo** para comprobarlo.

> El panel funciona porque `/start` escribe la fase y la ronda pendiente en `specs/estado.json`. La terminal
> sigue funcionando igual: puedes contestar en el panel o escribiendo en la terminal, como prefieras.

**Ajustes** (en **Archivo → Preferencias → Configuración**, busca «SDD Odoo»):

| Ajuste | Por defecto | Para qué |
|---|---|---|
| `sddOdoo.comandoAgy` | `agy` | Comando que abre Antigravity CLI |
| `sddOdoo.esperaStartMs` | `4000` | Milisegundos que espera antes de escribir `/start`. Súbelo si `agy` tarda en arrancar |
| `sddOdoo.comandoPython` | `python` | Python que usa el botón de validar |

### 6. Lo que tienes que saber al contestar

- La opción **(Recomendado)** (★ en el panel) es la que sale de tus apuntes.
- Lo marcado como **[EXTERNO]** (en naranja en el panel) es información que **no está en tus ficheros**.
  Léelo bien antes de aprobarlo: si no lo apruebas, no se usa.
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
| No veo el icono **SDD Odoo 20** en VS Code | Comprueba que has abierto la carpeta `SDD-Gemini` (no una carpeta de dentro) y recarga la ventana |
| `code` o `npm` no se reconocen | Instala Node.js o, en VS Code, `Ctrl+Shift+P` → **Shell Command: Install 'code' command in PATH**. Abre una ventana nueva |
| El botón escribe `/start` antes de que `agy` arranque | Sube el ajuste `sddOdoo.esperaStartMs` (por ejemplo a `8000`) o escribe `/start` tú en la terminal |
| Las preguntas no salen en el panel | Contesta en la terminal; si pasa siempre, recarga las skills con `/skills reload` |
| «Enviar ronda» dice que no encuentra la terminal | Lanza `agy` con **▶ Iniciar /start** para que la terminal se llame «SDD · agy» |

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
├── scripts/                     # listar_entrada, extraer_docx, validar_modulo, empaquetar
└── vscode-sdd/                  # extensión de VS Code (interfaz opcional)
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

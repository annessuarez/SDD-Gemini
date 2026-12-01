# SDD Odoo 20 — extensión de VS Code

Barra lateral para usar el orquestador `/start` de SDD-Gemini con Antigravity CLI (`agy`).

- **Fases** del flujo en pasos horizontales (Leer → Preguntas → Spec → Generar → Revisar → Entrega).
- **▶ Iniciar /start**: abre `agy` en la terminal «SDD · agy» y escribe `/start`.
- **✓ Validar módulo**: ejecuta `python scripts/validar_modulo.py resultado/<modulo> --odoo 20`.
- **Rondas de preguntas** como tarjetas: eliges las opciones y «Enviar ronda» escribe
  `1a, 2b, 3: texto` en la terminal de `agy`.

El orquestador escribe `specs/estado.json` (ver `.agents/skills/start/SKILL.md`) y el panel lo lee.

## Instalar

```powershell
cd vscode-sdd
npm install
npm run package
code --install-extension sdd-odoo-0.1.0.vsix
```

Después abre la carpeta de SDD-Gemini en VS Code: aparece un icono nuevo en la barra de actividad.

## Ajustes

| Ajuste | Por defecto | Para qué |
|---|---|---|
| `sddOdoo.comandoAgy` | `agy` | Comando que abre Antigravity CLI |
| `sddOdoo.esperaStartMs` | `4000` | Espera antes de escribir `/start` (súbelo si agy tarda en arrancar) |
| `sddOdoo.comandoPython` | `python` | Python para el validador |

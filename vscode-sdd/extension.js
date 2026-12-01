// Extensión "SDD Odoo 20": barra lateral para el orquestador /start de SDD-Gemini.
//
// El orquestador (agy) escribe specs/estado.json con la fase actual y la ronda de
// preguntas pendiente. Este panel lo lee, pinta las preguntas como tarjetas y, al
// pulsar «Enviar», escribe la respuesta («1a, 2b, 3: texto») en la terminal de agy.

const vscode = require('vscode');
const fs = require('fs');
const path = require('path');

const NOMBRE_TERMINAL_AGY = 'SDD · agy';
const NOMBRE_TERMINAL_VALIDAR = 'SDD · Validar';
const CLAVE_ENVIADAS = 'sddOdoo.rondasEnviadas';

function activate(context) {
  const proveedor = new PanelSdd(context);
  context.subscriptions.push(
    vscode.window.registerWebviewViewProvider('sddOdoo.panel', proveedor, {
      webviewOptions: { retainContextWhenHidden: true },
    }),
    vscode.commands.registerCommand('sddOdoo.iniciar', () => iniciarStart()),
    vscode.commands.registerCommand('sddOdoo.validar', () => validarModulo()),
  );

  const raiz = carpetaRaiz();
  if (raiz) {
    const vigilante = vscode.workspace.createFileSystemWatcher(
      new vscode.RelativePattern(raiz, '{specs,resultado,entrada}/**'),
    );
    const refrescar = () => proveedor.refrescarPronto();
    vigilante.onDidCreate(refrescar);
    vigilante.onDidChange(refrescar);
    vigilante.onDidDelete(refrescar);
    context.subscriptions.push(vigilante);
  }
}

function deactivate() {}

// ---------------------------------------------------------------------------
// Utilidades de ficheros
// ---------------------------------------------------------------------------

function carpetaRaiz() {
  const carpetas = vscode.workspace.workspaceFolders || [];
  for (const c of carpetas) {
    if (fs.existsSync(path.join(c.uri.fsPath, '.agents', 'skills', 'start', 'SKILL.md'))) {
      return c.uri.fsPath;
    }
  }
  return carpetas.length ? carpetas[0].uri.fsPath : null;
}

function normalizar(nombre) {
  return nombre.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
}

function listar(dir) {
  try {
    return fs.readdirSync(dir, { withFileTypes: true });
  } catch {
    return [];
  }
}

function modulosGenerados(raiz) {
  const res = path.join(raiz, 'resultado');
  return listar(res)
    .filter((e) => e.isDirectory() && fs.existsSync(path.join(res, e.name, '__manifest__.py')))
    .map((e) => e.name);
}

function leerEstado(raiz) {
  const ruta = path.join(raiz, 'specs', 'estado.json');
  let estado = null;
  let errorJson = null;
  if (fs.existsSync(ruta)) {
    try {
      estado = JSON.parse(fs.readFileSync(ruta, 'utf8'));
    } catch (e) {
      errorJson = `specs/estado.json no es JSON válido: ${e.message}`;
    }
  }

  // Ficheros de entrada obligatorios
  const nombres = listar(path.join(raiz, 'entrada')).filter((e) => e.isFile()).map((e) => normalizar(e.name));
  const entrada = {
    enunciado: nombres.includes('enunciado.docx'),
    apuntes: nombres.includes('apuntes.docx'),
  };

  if (estado && typeof estado === 'object') {
    return {
      fase: Number(estado.fase) || 0,
      detalle: estado.detalle || '',
      terminado: !!estado.terminado,
      ronda: estado.ronda || null,
      inferido: false,
      entrada,
      errorJson,
    };
  }

  // Sin estado.json: se deduce la fase por los ficheros que existen.
  let fase = 0;
  let detalle = 'Aún no se ha lanzado /start.';
  if (fs.existsSync(path.join(raiz, 'specs', 'contexto.md'))) {
    fase = 2;
    detalle = 'specs/contexto.md ya existe.';
  }
  if (fs.existsSync(path.join(raiz, 'specs', 'spec.md'))) {
    fase = 3;
    detalle = 'specs/spec.md ya existe.';
  }
  if (modulosGenerados(raiz).length) {
    fase = 5;
    detalle = 'Hay un módulo generado en resultado/.';
  }
  if (listar(path.join(raiz, 'resultado')).some((e) => e.isFile() && e.name.endsWith('.zip'))) {
    fase = 6;
    detalle = 'Hay un zip en resultado/.';
  }
  return { fase, detalle, terminado: false, ronda: null, inferido: true, entrada, errorJson };
}

// ---------------------------------------------------------------------------
// Terminales
// ---------------------------------------------------------------------------

function buscarTerminal(nombre) {
  return vscode.window.terminals.find((t) => t.name === nombre && t.exitStatus === undefined);
}

function escribirEnTui(terminal, texto) {
  // Los CLI con interfaz de texto esperan Enter como \r, enviado aparte del texto.
  terminal.sendText(texto, false);
  setTimeout(() => terminal.sendText('\r', false), 150);
}

function iniciarStart() {
  const raiz = carpetaRaiz();
  if (!raiz) {
    vscode.window.showErrorMessage('Abre la carpeta de SDD-Gemini en VS Code.');
    return;
  }
  const config = vscode.workspace.getConfiguration('sddOdoo');
  let terminal = buscarTerminal(NOMBRE_TERMINAL_AGY);
  if (terminal) {
    terminal.show();
    escribirEnTui(terminal, '/start');
    return;
  }
  terminal = vscode.window.createTerminal({ name: NOMBRE_TERMINAL_AGY, cwd: raiz });
  terminal.show();
  terminal.sendText(config.get('comandoAgy', 'agy'), true);
  setTimeout(() => escribirEnTui(terminal, '/start'), config.get('esperaStartMs', 4000));
}

async function validarModulo() {
  const raiz = carpetaRaiz();
  if (!raiz) return;
  const modulos = modulosGenerados(raiz);
  if (!modulos.length) {
    vscode.window.showWarningMessage('No hay ningún módulo en resultado/ (carpeta con __manifest__.py).');
    return;
  }
  let modulo = modulos[0];
  if (modulos.length > 1) {
    modulo = await vscode.window.showQuickPick(modulos, { placeHolder: '¿Qué módulo quieres validar?' });
    if (!modulo) return;
  }
  const python = vscode.workspace.getConfiguration('sddOdoo').get('comandoPython', 'python');
  let terminal = buscarTerminal(NOMBRE_TERMINAL_VALIDAR);
  if (!terminal) terminal = vscode.window.createTerminal({ name: NOMBRE_TERMINAL_VALIDAR, cwd: raiz });
  terminal.show();
  terminal.sendText(`${python} scripts/validar_modulo.py "resultado/${modulo}" --odoo 20`, true);
}

async function enviarRespuesta(texto) {
  let terminal = buscarTerminal(NOMBRE_TERMINAL_AGY);
  if (!terminal) {
    const activa = vscode.window.activeTerminal;
    if (activa && activa.exitStatus === undefined) {
      const ok = await vscode.window.showInformationMessage(
        `No encuentro la terminal «${NOMBRE_TERMINAL_AGY}». ¿Envío la respuesta a la terminal «${activa.name}»?`,
        'Enviar',
        'Copiar al portapapeles',
      );
      if (ok === 'Enviar') terminal = activa;
      else if (ok === 'Copiar al portapapeles') {
        await vscode.env.clipboard.writeText(texto);
        return 'copiada';
      } else return null;
    } else {
      await vscode.env.clipboard.writeText(texto);
      vscode.window.showWarningMessage(
        'agy no está abierto en una terminal. He copiado la respuesta al portapapeles; pégala donde esté agy.',
      );
      return 'copiada';
    }
  }
  terminal.show(true);
  escribirEnTui(terminal, texto);
  return 'enviada';
}

// ---------------------------------------------------------------------------
// Panel (webview de la barra lateral)
// ---------------------------------------------------------------------------

class PanelSdd {
  constructor(context) {
    this.context = context;
    this.vista = null;
    this.temporizador = null;
  }

  resolveWebviewView(vista) {
    this.vista = vista;
    const media = vscode.Uri.joinPath(this.context.extensionUri, 'media');
    vista.webview.options = { enableScripts: true, localResourceRoots: [media] };
    vista.webview.html = this.html(vista.webview, media);

    vista.webview.onDidReceiveMessage(async (msg) => {
      switch (msg.tipo) {
        case 'listo':
          this.refrescar();
          break;
        case 'iniciar':
          iniciarStart();
          break;
        case 'validar':
          validarModulo();
          break;
        case 'enviar': {
          const resultado = await enviarRespuesta(msg.texto);
          if (resultado) {
            const enviadas = this.context.workspaceState.get(CLAVE_ENVIADAS, {});
            enviadas[msg.rondaId] = msg.texto;
            await this.context.workspaceState.update(CLAVE_ENVIADAS, enviadas);
            this.refrescar();
          }
          break;
        }
        case 'reabrir': {
          const enviadas = this.context.workspaceState.get(CLAVE_ENVIADAS, {});
          delete enviadas[msg.rondaId];
          await this.context.workspaceState.update(CLAVE_ENVIADAS, enviadas);
          this.refrescar();
          break;
        }
      }
    });
    vista.onDidChangeVisibility(() => vista.visible && this.refrescar());
  }

  refrescarPronto() {
    clearTimeout(this.temporizador);
    this.temporizador = setTimeout(() => this.refrescar(), 250);
  }

  refrescar() {
    if (!this.vista) return;
    const raiz = carpetaRaiz();
    if (!raiz) {
      this.vista.webview.postMessage({ tipo: 'estado', estado: null });
      return;
    }
    const estado = leerEstado(raiz);
    const enviadas = this.context.workspaceState.get(CLAVE_ENVIADAS, {});
    if (estado.ronda) {
      const id = String(estado.ronda.id || `ronda-${estado.ronda.numero || ''}-${estado.ronda.tema || ''}`);
      estado.ronda.id = id;
      estado.respuestaEnviada = enviadas[id] || null;
    }
    this.vista.webview.postMessage({ tipo: 'estado', estado });
  }

  html(webview, media) {
    const nonce = Array.from({ length: 32 }, () => Math.floor(Math.random() * 36).toString(36)).join('');
    const css = webview.asWebviewUri(vscode.Uri.joinPath(media, 'panel.css'));
    const js = webview.asWebviewUri(vscode.Uri.joinPath(media, 'panel.js'));
    return `<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src ${webview.cspSource}; script-src 'nonce-${nonce}';">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link href="${css}" rel="stylesheet">
<title>SDD Odoo 20</title>
</head>
<body>
<div id="app"></div>
<script nonce="${nonce}" src="${js}"></script>
</body>
</html>`;
  }
}

module.exports = { activate, deactivate };

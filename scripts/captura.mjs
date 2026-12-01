// Captura una pantalla con Chrome sin ventana: PNG para revisar el diseño y las evidencias, PDF para presentar.
// Uso: node scripts/captura.mjs <url> <salida.png|salida.pdf> [ancho] [alto] [--usuario maldana] [--js "código"] [--esperar ms]
// --usuario entra con ese usuario de prueba. --js corre en la página antes de capturar (puede ser async).
// Requiere Node 22 o más (el proyecto usa 26) y google-chrome-stable (o el Chrome que diga la variable CHROME).
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const argumentos = process.argv.slice(2);
const opcion = (nombre) => {
  const indice = argumentos.indexOf(nombre);
  return indice === -1 ? undefined : argumentos.splice(indice, 2)[1];
};
const usuario = opcion('--usuario');
const codigo = opcion('--js');
const espera = Number(opcion('--esperar') ?? 800);
const [url, salida, ancho = '1280', alto = '820'] = argumentos;

if (!url || !salida) {
  console.error('Uso: node scripts/captura.mjs <url> <salida.png|salida.pdf> [ancho] [alto] [--usuario u] [--js "código"] [--esperar ms]');
  process.exit(1);
}

const pausa = (ms) => new Promise((resolver) => setTimeout(resolver, ms));
const puerto = 9400 + Math.floor(Math.random() * 500);
const perfil = mkdtempSync(join(tmpdir(), 'captura-'));
const chrome = spawn(
  process.env.CHROME ?? 'google-chrome-stable',
  ['--headless=new', `--remote-debugging-port=${puerto}`, '--no-first-run', '--hide-scrollbars', `--user-data-dir=${perfil}`],
  { stdio: 'ignore' },
);

try {
  const pagina = await abrirPestana();
  const enviar = conectar(pagina.webSocketDebuggerUrl);
  const { width, height } = { width: Number(ancho), height: Number(alto) };

  await enviar('Page.enable');
  await enviar('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: width < 600 });

  if (usuario) {
    const origen = new URL(url).origin;
    const sesion = await fetch(`${origen}/api/auth/login`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ usuario }),
    }).then((respuesta) => {
      if (!respuesta.ok) throw new Error(`No se pudo entrar como ${usuario}: la API respondió ${respuesta.status}`);
      return respuesta.json();
    });
    await navegar(enviar, origen);
    await evaluar(
      enviar,
      `localStorage.setItem('token', ${JSON.stringify(JSON.stringify(sesion.token))});
       localStorage.setItem('perfil', ${JSON.stringify(JSON.stringify(sesion.usuario))});`,
    );
  }

  await navegar(enviar, url);
  if (usuario) {
    // La app lee la sesión al arrancar: se recarga para que vea el token recién guardado
    const carga = enviar.alCargar();
    await enviar('Page.reload');
    await carga;
  }
  await pausa(espera);
  if (codigo) await evaluar(enviar, `(async () => { ${codigo} })()`);
  await pausa(espera);

  if (salida.endsWith('.pdf')) {
    // El tamaño de hoja lo pone el @page de la página
    const { data } = await enviar('Page.printToPDF', { printBackground: true, preferCSSPageSize: true });
    writeFileSync(salida, Buffer.from(data, 'base64'));
  } else {
    const { cssContentSize } = await enviar('Page.getLayoutMetrics');
    const { data } = await enviar('Page.captureScreenshot', {
      format: 'png',
      captureBeyondViewport: true,
      clip: { x: 0, y: 0, width, height: Math.max(height, Math.ceil(cssContentSize.height)), scale: 1 },
    });
    writeFileSync(salida, Buffer.from(data, 'base64'));
  }
  console.log(salida);
} finally {
  chrome.kill();
  await pausa(300);
  rmSync(perfil, { recursive: true, force: true });
}

async function abrirPestana() {
  for (let intento = 0; intento < 50; intento++) {
    try {
      return await fetch(`http://127.0.0.1:${puerto}/json/new?about:blank`, { method: 'PUT' }).then((respuesta) => respuesta.json());
    } catch {
      await pausa(100);
    }
  }
  throw new Error('Chrome no respondió en el puerto de depuración');
}

function conectar(direccion) {
  const socket = new WebSocket(direccion);
  const pendientes = new Map();
  const abierto = new Promise((resolver) => socket.addEventListener('open', resolver, { once: true }));
  let siguiente = 1;
  socket.addEventListener('message', ({ data }) => {
    const mensaje = JSON.parse(data);
    if (mensaje.method === 'Page.loadEventFired') pendientes.get('carga')?.();
    if (!mensaje.id || !pendientes.has(mensaje.id)) return;
    const { resolver, rechazar } = pendientes.get(mensaje.id);
    pendientes.delete(mensaje.id);
    mensaje.error ? rechazar(new Error(mensaje.error.message)) : resolver(mensaje.result);
  });
  const enviar = async (method, params = {}) => {
    await abierto;
    const id = siguiente++;
    socket.send(JSON.stringify({ id, method, params }));
    return new Promise((resolver, rechazar) => pendientes.set(id, { resolver, rechazar }));
  };
  enviar.alCargar = () => new Promise((resolver) => pendientes.set('carga', resolver));
  return enviar;
}

async function navegar(enviar, direccion) {
  const carga = enviar.alCargar();
  const { loaderId } = await enviar('Page.navigate', { url: direccion });
  // Sin loaderId la navegación quedó dentro de la misma página: no hay carga que esperar
  if (loaderId) await carga;
}

async function evaluar(enviar, expresion) {
  const { exceptionDetails } = await enviar('Runtime.evaluate', { expression: expresion, awaitPromise: true });
  if (exceptionDetails) throw new Error(`Error en --js: ${exceptionDetails.exception?.description ?? exceptionDetails.text}`);
}

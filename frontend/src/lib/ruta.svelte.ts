// Navegación por el hash de la URL: #/preguntar y #/subir. Funciona con atrás y adelante del navegador.

export type Vista = 'preguntar' | 'subir';

function vistaActual(): Vista {
  return location.hash === '#/subir' ? 'subir' : 'preguntar';
}

export const ruta = $state({ vista: vistaActual() });

window.addEventListener('hashchange', () => {
  ruta.vista = vistaActual();
});

export function ir(vista: Vista): void {
  location.hash = `#/${vista}`;
}

// Navegación por el hash de la URL: #/preguntar y #/subir. El cambio de pantalla usa View Transitions.

import { tick } from 'svelte';

export type Vista = 'preguntar' | 'subir';

function vistaActual(): Vista {
  return location.hash === '#/subir' ? 'subir' : 'preguntar';
}

export const ruta = $state({ vista: vistaActual() });

window.addEventListener('hashchange', () => {
  const cambiar = async () => {
    ruta.vista = vistaActual();
    await tick();
  };
  if (document.startViewTransition) document.startViewTransition(cambiar);
  else cambiar();
});

export function ir(vista: Vista): void {
  location.hash = `#/${vista}`;
}

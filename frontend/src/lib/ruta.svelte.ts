// Rutas de la SPA: /preguntar y /subir. La Navigation API toma los enlaces y el botón atrás sin recargar,
// y el cambio de pantalla usa View Transitions. Sin Navigation API, los enlaces recargan y todo sigue andando.

import { flushSync } from 'svelte';

export type Vista = 'preguntar' | 'subir';

function vistaDe(url: string): Vista {
  return new URL(url).pathname === '/subir' ? 'subir' : 'preguntar';
}

export const ruta = $state({ vista: vistaDe(location.href) });

window.navigation?.addEventListener('navigate', (evento) => {
  const destino = new URL(evento.destination.url);
  if (!evento.canIntercept || evento.downloadRequest !== null || destino.origin !== location.origin || destino.pathname.startsWith('/api')) return;

  evento.intercept({
    async handler() {
      const cambiar = () => flushSync(() => (ruta.vista = vistaDe(destino.href)));
      if (document.startViewTransition) await document.startViewTransition(cambiar).updateCallbackDone;
      else cambiar();
    },
  });
});

export function ir(vista: Vista): void {
  if (window.navigation) window.navigation.navigate(`/${vista}`);
  else location.assign(`/${vista}`);
}

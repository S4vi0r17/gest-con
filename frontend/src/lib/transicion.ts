// Cambio de estado con View Transitions: la cabecera queda y el contenido cambia con resorte (app.css).
// Sin soporte o con «reducir movimiento», el cambio es inmediato.

import { flushSync } from 'svelte';

export function conTransicion(cambio: () => void): Promise<void> {
  if (!document.startViewTransition || matchMedia('(prefers-reduced-motion: reduce)').matches) {
    cambio();
    return Promise.resolve();
  }
  return document.startViewTransition(() => flushSync(cambio)).updateCallbackDone;
}

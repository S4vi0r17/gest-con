// Rutas de la SPA: /preguntar, /proyectos, /subir, /panel y /borradores/{id}. La Navigation API toma los
// enlaces y el botón atrás sin recargar, y el cambio de pantalla usa View Transitions. Sin Navigation API,
// los enlaces recargan y todo sigue andando.

import { conTransicion } from './transicion';

export type Vista = 'preguntar' | 'proyectos' | 'subir' | 'panel' | 'borrador';

type Ruta = {
  vista: Vista;
  /** El borrador abierto en /borradores/{id}. */
  id: number | null;
  /** Lo que va después del `?`: `pregunta` en /preguntar y `aviso` en un borrador. */
  parametros: Record<string, string>;
};

const SIMPLES: Vista[] = ['preguntar', 'proyectos', 'subir', 'panel'];

function leer(url: string): Ruta {
  const { pathname, searchParams } = new URL(url);
  const parametros = Object.fromEntries(searchParams);
  const borrador = /^\/borradores\/(\d+)$/.exec(pathname);
  if (borrador) return { vista: 'borrador', id: Number(borrador[1]), parametros };
  const vista = SIMPLES.find((simple) => pathname === `/${simple}`) ?? 'preguntar';
  return { vista, id: null, parametros };
}

export const ruta = $state(leer(location.href));

window.navigation?.addEventListener('navigate', (evento) => {
  const destino = new URL(evento.destination.url);
  if (!evento.canIntercept || evento.downloadRequest !== null || destino.origin !== location.origin || destino.pathname.startsWith('/api')) return;

  evento.intercept({ handler: () => conTransicion(() => Object.assign(ruta, leer(destino.href))) });
});

/** Va a una dirección de la SPA: `/subir`, `/borradores/3` o `/preguntar?pregunta=…`. */
export function ir(direccion: string): void {
  if (window.navigation) window.navigation.navigate(direccion);
  else location.assign(direccion);
}

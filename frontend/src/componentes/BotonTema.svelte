<!-- Cambia entre claro y oscuro: el tema nuevo se abre en círculo desde el botón, con View Transitions. -->
<script lang="ts">
  import Luna from '@lucide/svelte/icons/moon';
  import Sol from '@lucide/svelte/icons/sun';
  import { toggleMode } from 'mode-watcher';
  import { flushSync } from 'svelte';

  import { Button } from '$lib/components/ui/button';
  import { sesion } from '../lib/sesion.svelte';

  async function cambiar(evento: MouseEvent) {
    const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!document.startViewTransition || quieto) return toggleMode();

    // Centro del círculo: el botón, también si se usó el teclado
    const caja = (evento.currentTarget as HTMLElement).getBoundingClientRect();
    const x = caja.left + caja.width / 2;
    const y = caja.top + caja.height / 2;
    const radio = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));

    const raiz = document.documentElement;
    raiz.dataset.cambioTema = '';
    const transicion = document.startViewTransition(() => flushSync(toggleMode));
    await transicion.ready;
    raiz.animate(
      { clipPath: [`circle(0 at ${x}px ${y}px)`, `circle(${radio}px at ${x}px ${y}px)`] },
      { duration: 700, easing: 'cubic-bezier(0.2, 0, 0, 1)', pseudoElement: '::view-transition-new(root)' },
    );
    await transicion.finished;
    delete raiz.dataset.cambioTema;
  }
</script>

<Button variant="ghost" size="icon" onclick={cambiar} aria-label={sesion.t.cambiarTema} title={sesion.t.cambiarTema}>
  <Sol class="size-5 dark:hidden" />
  <Luna class="hidden size-5 dark:block" />
</Button>

<!-- Cambia el idioma de la interfaz. Los textos que cambian aparecen enfocándose, en ola de arriba abajo. -->
<script lang="ts">
  import { flushSync } from 'svelte';

  import { sesion } from '../lib/sesion.svelte';
  import type { Idioma } from '../lib/textos';

  const opciones: { idioma: Idioma; nombre: string }[] = [
    { idioma: 'es', nombre: 'ES' },
    { idioma: 'en', nombre: 'EN' },
  ];

  // Texto propio de cada elemento, sin el de sus hijos
  function textos(): Map<Element, string> {
    const mapa = new Map<Element, string>();
    const recorrido = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (recorrido.nextNode()) {
      const nodo = recorrido.currentNode;
      const padre = nodo.parentElement;
      if (padre && nodo.textContent?.trim()) mapa.set(padre, (mapa.get(padre) ?? '') + nodo.textContent);
    }
    return mapa;
  }

  function cambiar(idioma: Idioma) {
    if (idioma === sesion.idioma) return;
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return sesion.cambiarIdioma(idioma);

    const antes = textos();
    flushSync(() => sesion.cambiarIdioma(idioma));
    const despues = textos();

    const resorte = getComputedStyle(document.documentElement).getPropertyValue('--ease-resorte');
    let orden = 0;
    for (const [elemento, texto] of despues) {
      if (antes.get(elemento) === texto) continue;
      elemento.animate(
        { opacity: [0, 1], filter: ['blur(6px)', 'blur(0)'], translate: ['0 0.35em', '0 0'] },
        { duration: 700, easing: resorte, delay: Math.min(orden++, 24) * 16, fill: 'backwards' },
      );
    }
  }
</script>

<div class="inline-flex rounded-full bg-muted p-1" role="group" aria-label={sesion.t.idiomaInterfaz}>
  {#each opciones as opcion (opcion.idioma)}
    <button
      type="button"
      class="min-h-9 rounded-full px-3 font-mono text-sm font-medium transition-colors {sesion.idioma === opcion.idioma ? 'bg-card text-foreground shadow-sm' : 'text-muted-foreground hover:text-foreground'}"
      aria-pressed={sesion.idioma === opcion.idioma}
      onclick={() => cambiar(opcion.idioma)}
    >
      {opcion.nombre}
    </button>
  {/each}
</div>

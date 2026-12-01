<script lang="ts">
  import { sesion } from '../lib/sesion.svelte';
  import type { Idioma } from '../lib/textos';

  const opciones: { idioma: Idioma; nombre: string }[] = [
    { idioma: 'es', nombre: 'Español' },
    { idioma: 'en', nombre: 'English' },
  ];
</script>

<div class="inline-flex rounded-md border border-linea bg-superficie p-0.5 text-sm" role="group" aria-label={sesion.t.idiomaInterfaz}>
  {#each opciones as opcion (opcion.idioma)}
    <button
      type="button"
      class="rounded px-2.5 py-1 transition-colors {sesion.idioma === opcion.idioma ? 'bg-tinta text-white' : 'text-pizarra hover:text-tinta'}"
      aria-pressed={sesion.idioma === opcion.idioma}
      onclick={() => sesion.cambiarIdioma(opcion.idioma)}
    >
      {opcion.nombre}
    </button>
  {/each}
</div>

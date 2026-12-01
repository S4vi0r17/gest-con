<script lang="ts">
  import { sesion } from '../lib/sesion.svelte';
  import type { Idioma } from '../lib/textos';

  const opciones: { idioma: Idioma; nombre: string }[] = [
    { idioma: 'es', nombre: 'ES' },
    { idioma: 'en', nombre: 'EN' },
  ];
</script>

<div class="inline-flex rounded-full bg-muted p-1" role="group" aria-label={sesion.t.idiomaInterfaz}>
  {#each opciones as opcion (opcion.idioma)}
    <button
      type="button"
      class="min-h-9 rounded-full px-3 font-mono text-sm font-medium transition-colors {sesion.idioma === opcion.idioma ? 'bg-card text-foreground shadow-sm' : 'text-muted-foreground hover:text-foreground'}"
      aria-pressed={sesion.idioma === opcion.idioma}
      onclick={() => sesion.cambiarIdioma(opcion.idioma)}
    >
      {opcion.nombre}
    </button>
  {/each}
</div>

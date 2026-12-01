<!-- Valoración de 1 a 5 (RF5). Volver a valorar reemplaza el puntaje. -->
<script lang="ts">
  import { api, ErrorApi } from '../lib/api';
  import { sesion } from '../lib/sesion.svelte';

  let { respuestaId }: { respuestaId: number } = $props();

  let puntaje = $state(0);
  let encima = $state(0);
  let guardado = $state(false);
  let error = $state('');

  async function valorar(valor: number) {
    error = '';
    try {
      await api.valorar(respuestaId, valor);
      puntaje = valor;
      guardado = true;
    } catch (excepcion) {
      error = excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
    }
  }
</script>

<div class="flex flex-wrap items-center gap-2 text-sm">
  <span class="text-muted-foreground">{sesion.t.teSirvio}</span>
  <div class="flex" role="group" aria-label={sesion.t.teSirvio}>
    {#each [1, 2, 3, 4, 5] as valor (valor)}
      <button
        type="button"
        class="presionable grid size-9 place-items-center rounded-full text-xl leading-none {valor <= (encima || puntaje) ? 'text-resalte' : 'text-input hover:text-resalte'}"
        aria-label={`${valor} ${valor === 1 ? sesion.t.estrella : sesion.t.estrellas}`}
        aria-pressed={valor === puntaje}
        onmouseenter={() => (encima = valor)}
        onmouseleave={() => (encima = 0)}
        onclick={() => valorar(valor)}
      >
        {#key puntaje}<span class="salta inline-block" style:--i={valor}>★</span>{/key}
      </button>
    {/each}
  </div>
  {#if guardado}<span class="entra-resorte inline-block text-xs text-muted-foreground" role="status">{sesion.t.graciasValoracion}</span>{/if}
  {#if error}<span class="entra-resorte inline-block text-xs text-destructive" role="alert">{error}</span>{/if}
</div>

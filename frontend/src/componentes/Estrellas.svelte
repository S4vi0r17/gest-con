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

<div class="flex flex-wrap items-center gap-3 text-sm">
  <span class="text-pizarra">{sesion.t.teSirvio}</span>
  <div class="flex" role="group" aria-label={sesion.t.teSirvio}>
    {#each [1, 2, 3, 4, 5] as valor (valor)}
      <button
        type="button"
        class="p-0.5 text-xl leading-none transition-colors {valor <= (encima || puntaje) ? 'text-ambar' : 'text-linea hover:text-ambar'}"
        aria-label={`${valor} ${valor === 1 ? sesion.t.estrella : sesion.t.estrellas}`}
        aria-pressed={valor === puntaje}
        onmouseenter={() => (encima = valor)}
        onmouseleave={() => (encima = 0)}
        onclick={() => valorar(valor)}
      >
        ★
      </button>
    {/each}
  </div>
  {#if guardado}<span class="text-xs text-tenue" role="status">{sesion.t.graciasValoracion}</span>{/if}
  {#if error}<span class="text-xs text-error" role="alert">{error}</span>{/if}
</div>

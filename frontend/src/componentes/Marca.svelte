<!-- Símbolo Convergencia: de muchos repositorios, una respuesta, solo con lo que puedes leer (docs/identidad/marca.md). -->
<script lang="ts">
  import { sesion } from '../lib/sesion.svelte';

  let { grande = false }: { grande?: boolean } = $props();

  const alto = $derived(grande ? 'h-16' : 'h-8');
</script>

<div class="flex items-center gap-3">
  <!-- El símbolo cambia con el tema: trazos grafito sobre claro, trazos tiza sobre oscuro -->
  <img src="/simbolo-claro.svg" alt="" class="{alto} w-auto dark:hidden" />
  <img src="/simbolo.svg" alt="" class="{alto} hidden w-auto dark:block" />
  {#if grande}
    <span class="font-display text-2xl leading-tight font-bold">{sesion.t.titulo}</span>
  {:else}
    <span class="hidden font-display text-lg leading-tight font-bold sm:inline">{sesion.t.titulo}</span>
  {/if}
</div>

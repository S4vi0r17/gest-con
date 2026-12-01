<script lang="ts">
  import { ir, ruta, type Vista } from '../lib/ruta.svelte';
  import { sesion } from '../lib/sesion.svelte';
  import Marca from './Marca.svelte';
  import SelectorIdioma from './SelectorIdioma.svelte';

  const enlaces: { vista: Vista; texto: () => string }[] = [
    { vista: 'preguntar', texto: () => sesion.t.navPreguntar },
    { vista: 'subir', texto: () => sesion.t.navSubir },
  ];
</script>

<header class="border-b border-linea bg-superficie">
  <div class="mx-auto flex max-w-6xl flex-wrap items-center gap-x-8 gap-y-3 px-4 py-3 md:px-6">
    <Marca />

    <nav class="order-last flex w-full gap-1 md:order-none md:w-auto" aria-label="Principal">
      {#each enlaces as enlace (enlace.vista)}
        <a
          href={`#/${enlace.vista}`}
          class="rounded-md px-3 py-1.5 text-sm transition-colors {ruta.vista === enlace.vista ? 'bg-acento-suave font-medium text-acento-oscuro' : 'text-pizarra hover:bg-fondo hover:text-tinta'}"
          aria-current={ruta.vista === enlace.vista ? 'page' : undefined}
          onclick={(evento) => {
            evento.preventDefault();
            ir(enlace.vista);
          }}
        >
          {enlace.texto()}
        </a>
      {/each}
    </nav>

    <div class="ml-auto flex items-center gap-3">
      <SelectorIdioma />
      {#if sesion.perfil}
        <div class="hidden text-right leading-tight sm:block">
          <span class="block text-sm font-medium">{sesion.perfil.nombre}</span>
          <span class="block text-xs text-pizarra">{sesion.t.roles[sesion.perfil.rol] ?? sesion.perfil.rol}</span>
        </div>
      {/if}
      <button type="button" class="rounded-md px-2.5 py-1.5 text-sm text-pizarra hover:bg-fondo hover:text-tinta" onclick={() => sesion.salir()}>
        {sesion.t.salir}
      </button>
    </div>
  </div>
</header>

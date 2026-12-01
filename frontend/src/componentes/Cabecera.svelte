<script lang="ts">
  import { Button } from '$lib/components/ui/button';
  import { ir, ruta, type Vista } from '../lib/ruta.svelte';
  import { sesion } from '../lib/sesion.svelte';
  import BotonTema from './BotonTema.svelte';
  import Marca from './Marca.svelte';
  import SelectorIdioma from './SelectorIdioma.svelte';

  const enlaces: { vista: Vista; texto: () => string }[] = [
    { vista: 'preguntar', texto: () => sesion.t.navPreguntar },
    { vista: 'subir', texto: () => sesion.t.navSubir },
  ];

  const iniciales = $derived(
    (sesion.perfil?.nombre ?? '')
      .split(' ')
      .map((parte) => parte[0])
      .slice(0, 2)
      .join(''),
  );
</script>

<header class="mx-auto flex max-w-7xl flex-wrap items-center gap-x-6 gap-y-3 px-4 py-4 md:px-8">
  <Marca />

  <nav class="order-last flex w-full gap-1 md:order-none md:w-auto" aria-label="Principal">
    {#each enlaces as enlace (enlace.vista)}
      <a
        href={`#/${enlace.vista}`}
        class="presionable min-h-11 content-center rounded-full px-4 text-sm font-medium {ruta.vista === enlace.vista ? 'bg-foreground text-background' : 'text-muted-foreground hover:bg-muted hover:text-foreground'}"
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

  <div class="ml-auto flex items-center gap-2">
    <SelectorIdioma />
    <BotonTema />
    {#if sesion.perfil}
      <div class="ml-1 hidden text-right leading-tight sm:block">
        <span class="block text-sm font-semibold">{sesion.perfil.nombre}</span>
        <span class="block text-xs text-muted-foreground">{sesion.t.roles[sesion.perfil.rol] ?? sesion.perfil.rol}</span>
      </div>
      <span class="grid size-10 place-items-center rounded-full bg-resalte text-sm font-bold text-resalte-foreground" aria-hidden="true">{iniciales}</span>
    {/if}
    <Button variant="ghost" size="sm" onclick={() => sesion.salir()}>{sesion.t.salir}</Button>
  </div>
</header>

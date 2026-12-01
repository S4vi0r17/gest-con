<script lang="ts">
  import { Button } from '$lib/components/ui/button';
  import { ruta, type Vista } from '../lib/ruta.svelte';
  import { sesion } from '../lib/sesion.svelte';
  import { conTransicion } from '../lib/transicion';
  import BotonTema from './BotonTema.svelte';
  import Marca from './Marca.svelte';
  import SelectorIdioma from './SelectorIdioma.svelte';

  type Enlace = { vista: Vista; texto: () => string };
  const todos: Enlace[] = [
    { vista: 'preguntar', texto: () => sesion.t.navPreguntar },
    { vista: 'proyectos', texto: () => sesion.t.navProyectos },
    { vista: 'subir', texto: () => sesion.t.navSubir },
  ];
  const panel: Enlace = { vista: 'panel', texto: () => sesion.t.navPanel };
  const enlaces = $derived(sesion.perfil?.rol === 'administrador' ? [...todos, panel] : todos);
  // El editor de un borrador se abre desde el panel: la pastilla queda en «Panel»
  const activa = $derived<Vista>(ruta.vista === 'borrador' ? 'panel' : ruta.vista);

  // La pastilla oscura sigue al enlace activo. Se mide en pantalla porque el ancho cambia con el idioma
  let enlacesDom = $state<Partial<Record<Vista, HTMLAnchorElement>>>({});
  let pastilla = $state<{ x: number; ancho: number } | null>(null);
  let animar = $state(false);

  $effect(() => {
    const activo = enlacesDom[activa];
    if (!activo) return;
    const medir = () => (pastilla = { x: activo.offsetLeft, ancho: activo.offsetWidth });
    medir();
    // En el celular la navegación se desplaza de lado: el enlace activo siempre queda a la vista
    activo.parentElement?.scrollTo({ left: activo.offsetLeft - 16, behavior: animar ? 'smooth' : 'instant' });
    const observador = new ResizeObserver(medir);
    for (const enlace of Object.values(enlacesDom)) observador.observe(enlace);
    requestAnimationFrame(() => (animar = true));
    return () => observador.disconnect();
  });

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

  <nav class="relative order-last -mx-4 flex w-[calc(100%+2rem)] gap-1 overflow-x-auto px-4 [scrollbar-width:none] md:order-none md:mx-0 md:w-auto md:px-0" aria-label="Principal">
    {#if pastilla}
      <span
        class="absolute inset-y-0 left-0 rounded-full bg-foreground {animar ? 'transition-[translate,width] duration-500 ease-(--ease-resorte)' : ''}"
        style:translate="{pastilla.x}px 0"
        style:width="{pastilla.ancho}px"
        aria-hidden="true"
      ></span>
    {/if}
    {#each enlaces as enlace (enlace.vista)}
      <a
        bind:this={enlacesDom[enlace.vista]}
        href={`/${enlace.vista}`}
        class="presionable relative min-h-11 shrink-0 content-center rounded-full px-4 text-sm font-medium {activa === enlace.vista ? 'text-background' : 'text-muted-foreground hover:text-foreground'}"
        aria-current={activa === enlace.vista ? 'page' : undefined}
      >
        {enlace.texto()}
      </a>
    {/each}
  </nav>

  <div class="ml-auto flex items-center gap-2">
    <SelectorIdioma />
    <BotonTema />
    {#if sesion.perfil}
      <div class="ml-1 hidden text-right leading-tight 2xl:block">
        <span class="block text-sm font-semibold">{sesion.perfil.nombre}</span>
        <span class="block text-xs text-muted-foreground">{sesion.t.roles[sesion.perfil.rol] ?? sesion.perfil.rol}</span>
      </div>
      <span class="grid size-10 place-items-center rounded-full bg-resalte text-sm font-bold text-resalte-foreground" aria-hidden="true">{iniciales}</span>
    {/if}
    <Button variant="ghost" size="sm" onclick={() => conTransicion(() => sesion.salir())}>{sesion.t.salir}</Button>
  </div>
</header>

<!-- Editor del ciclo SECI: el ingeniero completa los [COMPLETAR: …] del borrador, lo ve y lo publica. -->
<script lang="ts">
  import { Button } from '$lib/components/ui/button';
  import { Skeleton } from '$lib/components/ui/skeleton';
  import { api, ErrorApi, type Borrador, type Publicacion } from '../lib/api';
  import { aHtml } from '../lib/markdown';
  import { ir, ruta } from '../lib/ruta.svelte';
  import { sesion } from '../lib/sesion.svelte';

  let { id }: { id: number } = $props();

  const MARCADOR = '[COMPLETAR';

  let borrador = $state<Borrador | null>(null);
  let contenido = $state('');
  let guardadoComo = $state('');
  let accion = $state<'' | 'guardando' | 'publicando'>('');
  let publicacion = $state<Publicacion | null>(null);
  let error = $state('');

  const marcadores = $derived(contenido.split(MARCADOR).length - 1);
  const cambios = $derived(contenido !== guardadoComo);
  const sinMarcadoresDeLaIa = ruta.parametros.aviso === 'sin-marcadores';
  // La vista previa muestra el cuerpo; el encabezado YAML son metadatos para el índice
  const cuerpo = $derived(contenido.replace(/^---\n[\s\S]*?\n---\n/, ''));
  const vistaPrevia = $derived(
    aHtml(cuerpo).replace(/\[COMPLETAR:([^\]]*)\]/g, '<mark class="rounded-[6px] bg-warning px-1 text-warning-foreground">[COMPLETAR:$1]</mark>'),
  );

  $effect(() => {
    api
      .borrador(id)
      .then((datos) => {
        borrador = datos;
        contenido = guardadoComo = datos.contenido;
      })
      .catch((excepcion) => (error = mensaje(excepcion)));
  });

  async function guardar(): Promise<boolean> {
    accion = 'guardando';
    error = '';
    try {
      const datos = await api.guardarBorrador(id, contenido);
      guardadoComo = datos.contenido;
      return true;
    } catch (excepcion) {
      error = mensaje(excepcion);
      return false;
    } finally {
      accion = '';
    }
  }

  async function publicar() {
    if (cambios && !(await guardar())) return;
    accion = 'publicando';
    error = '';
    try {
      publicacion = await api.publicarBorrador(id);
    } catch (excepcion) {
      error = mensaje(excepcion);
    } finally {
      accion = '';
    }
  }

  function mensaje(excepcion: unknown): string {
    return excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
  }
</script>

<div class="mx-auto max-w-7xl px-4 pt-6 pb-16 md:px-8">
  <Button variant="ghost" size="sm" class="-ml-3.5" href="/panel">← {sesion.t.volverPanel}</Button>
  <h1 class="entra-resorte mt-2 text-4xl leading-none font-extrabold md:text-5xl">{sesion.t.borradorTitulo}</h1>

  {#if borrador}
    <div class="entra-resorte mt-4 max-w-3xl space-y-1" style:--i="1">
      <p class="text-sm text-muted-foreground">{sesion.t.borradorPregunta} · <span class="font-mono">{borrador.proyecto_nombre}</span></p>
      <p class="font-display text-2xl leading-snug font-bold">{borrador.pregunta}</p>
      {#if borrador.estado === 'borrador' && !publicacion}<p class="pt-2 text-muted-foreground">{sesion.t.borradorExplicacion}</p>{/if}
    </div>

    {#if sinMarcadoresDeLaIa && borrador.estado === 'borrador'}
      <p class="entra-resorte mt-6 rounded-md bg-warning px-4 py-3 text-warning-foreground" role="note">{sesion.t.avisoSinMarcadores}</p>
    {/if}

    {#if publicacion}
      <section class="entra-resorte mt-8 space-y-2 rounded-xl bg-card p-6 md:p-8" role="status">
        <p class="text-2xl font-bold">{sesion.t.publicado}</p>
        <p class="font-mono text-sm">{publicacion.proyecto} / {publicacion.ruta}</p>
        <p class="text-muted-foreground">{sesion.t.publicadoExplicacion}</p>
        <div class="flex flex-wrap gap-2 pt-2">
          <Button onclick={() => ir(`/preguntar?pregunta=${encodeURIComponent(publicacion?.pregunta ?? '')}`)}>{sesion.t.preguntarDeNuevo} →</Button>
          <Button variant="ghost" href={publicacion.enlace} target="_blank" rel="noreferrer">{sesion.t.abrirEnGitlab} ↗</Button>
        </div>
      </section>
    {:else if borrador.estado === 'publicado'}
      <p class="entra-resorte mt-8 rounded-lg bg-card p-5 text-muted-foreground">
        {sesion.t.yaPublicado}
        {#if borrador.documento}<span class="font-mono">{borrador.proyecto} / {borrador.documento}</span>{/if}
      </p>
    {:else}
      <div class="entra-resorte mt-8 grid gap-6 lg:grid-cols-2" style:--i="2">
        <label class="flex min-w-0 flex-col gap-2">
          <span class="text-sm font-semibold tracking-wide text-muted-foreground uppercase">{sesion.t.editor}</span>
          <textarea
            bind:value={contenido}
            spellcheck="false"
            class="min-h-[28rem] flex-1 resize-y rounded-xl bg-card p-5 font-mono text-sm leading-relaxed ring-[1.5px] ring-input outline-none focus:ring-2 focus:ring-ring"
          ></textarea>
        </label>
        <section class="flex min-w-0 flex-col gap-2" aria-label={sesion.t.vistaPrevia}>
          <span class="text-sm font-semibold tracking-wide text-muted-foreground uppercase">{sesion.t.vistaPrevia}</span>
          <div class="prosa flex-1 overflow-auto rounded-xl bg-card p-5 md:p-7">{@html vistaPrevia}</div>
        </section>
      </div>

      {#if error}
        <p class="entra-resorte mt-6 rounded-sm bg-destructive/12 px-4 py-3" role="alert"><b class="text-destructive">{sesion.t.etiquetaError}:</b> {error}</p>
      {/if}

      <!-- Fija abajo: el borrador es largo y publicar tiene que estar a la mano -->
      <div class="sticky bottom-0 mt-6 flex flex-wrap items-center justify-between gap-4 bg-background/90 py-4 backdrop-blur">
        <p class="text-sm" role="status">
          <span class={marcadores > 0 ? 'rounded-full bg-warning px-3 py-1 font-medium text-warning-foreground' : 'text-muted-foreground'}>{sesion.t.quedan(marcadores)}</span>
          <span class="ml-2 text-muted-foreground">{cambios ? sesion.t.sinGuardar : sesion.t.guardado}</span>
        </p>
        <div class="flex gap-2">
          <Button variant="ghost" onclick={guardar} disabled={!cambios || accion !== ''}>{accion === 'guardando' ? sesion.t.guardando : sesion.t.guardar}</Button>
          <Button onclick={publicar} disabled={marcadores > 0 || accion !== ''}>{accion === 'publicando' ? sesion.t.publicando : sesion.t.publicar}</Button>
        </div>
      </div>
    {/if}
  {:else if error}
    <p class="entra-resorte mt-8 rounded-sm bg-destructive/12 px-4 py-3" role="alert"><b class="text-destructive">{sesion.t.etiquetaError}:</b> {error}</p>
  {:else}
    <div class="mt-8 space-y-3" aria-busy="true">
      <p class="text-muted-foreground">{sesion.t.cargando}</p>
      <Skeleton class="h-80 w-full rounded-xl" />
    </div>
  {/if}
</div>

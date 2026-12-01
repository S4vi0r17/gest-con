<!-- Un vacío de conocimiento del panel: la pregunta, cuántas veces se hizo y su paso en el ciclo SECI. -->
<script lang="ts">
  import { untrack } from 'svelte';

  import { Button } from '$lib/components/ui/button';
  import * as Select from '$lib/components/ui/select';
  import { Skeleton } from '$lib/components/ui/skeleton';
  import { api, ErrorApi, type Proyecto, type Vacio } from '../lib/api';
  import { ir } from '../lib/ruta.svelte';
  import { sesion } from '../lib/sesion.svelte';

  // orden escalona la entrada de la lista
  let { vacio, proyectos, orden = 0 }: { vacio: Vacio; proyectos: Proyecto[]; orden?: number } = $props();

  // Big Data por defecto: es el proyecto de la demo y el de más documentos
  let proyecto = $state(untrack(() => proyectos.find((p) => p.ruta === 'big-data')?.ruta ?? proyectos[0]?.ruta ?? ''));
  let redactando = $state(false);
  let error = $state('');

  const fecha = $derived(new Date(vacio.ultima).toLocaleString(sesion.idioma, { dateStyle: 'medium', timeStyle: 'short' }));

  async function redactar() {
    redactando = true;
    error = '';
    try {
      const borrador = await api.redactarBorrador(vacio.id, proyecto);
      ir(`/borradores/${borrador.id}${borrador.advertencia ? '?aviso=sin-marcadores' : ''}`);
    } catch (excepcion) {
      error = excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
      redactando = false;
    }
  }
</script>

<li class="entra-resorte space-y-3 rounded-lg bg-card p-5" style:--i={orden}>
  <div class="flex flex-wrap items-start justify-between gap-3">
    <p class="font-display text-xl leading-snug font-bold">{vacio.pregunta}</p>
    {#if vacio.documento}
      <span class="rounded-full bg-accent px-3 py-1 text-xs font-semibold text-accent-foreground">{sesion.t.resuelto}</span>
    {/if}
  </div>
  <p class="text-sm text-muted-foreground">
    {sesion.t.veces(vacio.veces)} · {sesion.t.idiomas[vacio.idioma ?? ''] ?? vacio.idioma} · <time class="font-mono" datetime={vacio.ultima}>{fecha}</time>
  </p>

  {#if vacio.documento}
    <Button variant="ghost" size="sm" class="-ml-3.5" href={vacio.documento.enlace} target="_blank" rel="noreferrer">
      <span class="font-mono">{vacio.documento.proyecto} / {vacio.documento.ruta}</span> ↗
    </Button>
  {:else if vacio.borrador}
    <Button size="sm" href={`/borradores/${vacio.borrador.id}`}>{sesion.t.abrirBorrador}</Button>
  {:else}
    <div class="flex flex-col gap-2 sm:flex-row sm:items-center">
      <Select.Root type="single" bind:value={proyecto}>
        <Select.Trigger class="w-full sm:w-56" aria-label={sesion.t.proyectoDestino}>{proyectos.find((p) => p.ruta === proyecto)?.nombre ?? ''}</Select.Trigger>
        <Select.Content>
          {#each proyectos as opcion (opcion.ruta)}
            <Select.Item value={opcion.ruta} label={opcion.nombre} />
          {/each}
        </Select.Content>
      </Select.Root>
      <Button size="sm" disabled={redactando || !proyecto} onclick={redactar}>{redactando ? sesion.t.redactando : sesion.t.redactarBorrador}</Button>
    </div>
    <!-- La IA tarda unos segundos: el esqueleto anticipa el borrador, como la respuesta en Preguntar -->
    {#if redactando}
      <div class="entra-resorte space-y-2 pt-1" aria-busy="true">
        <Skeleton class="h-3.5 w-1/3 rounded-full" />
        <Skeleton class="h-3.5 w-11/12 rounded-full" />
        <Skeleton class="h-3.5 w-8/12 rounded-full" />
      </div>
    {/if}
  {/if}

  {#if error}<p class="entra-resorte text-sm text-destructive" role="alert">{error}</p>{/if}
</li>

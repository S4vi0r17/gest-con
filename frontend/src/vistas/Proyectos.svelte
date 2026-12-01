<!-- Un proyecto: su estado según los informes (CU3) y qué leer primero para empezar en él (CU4). -->
<script lang="ts">
  import { untrack } from 'svelte';

  import { Button } from '$lib/components/ui/button';
  import { Label } from '$lib/components/ui/label';
  import * as Select from '$lib/components/ui/select';
  import { Skeleton } from '$lib/components/ui/skeleton';
  import Respuesta, { responder, type Consulta } from '../componentes/Respuesta.svelte';
  import { api, ErrorApi, type Proyecto, type RutaDeLectura } from '../lib/api';
  import { sesion } from '../lib/sesion.svelte';

  let proyectos = $state<Proyecto[]>([]);
  let proyecto = $state('');
  let estado = $state<Consulta | null>(null);
  let lectura = $state<RutaDeLectura | null>(null);
  let error = $state('');
  let siguienteId = 1;

  const nombre = $derived(proyectos.find((p) => p.ruta === proyecto)?.nombre ?? '');

  $effect(() => {
    api
      .proyectos()
      .then((lista) => {
        // El glosario no es un proyecto en el que se empiece: es una referencia de todos
        proyectos = lista.filter((p) => p.ruta !== 'glosario');
        proyecto ||= proyectos.find((p) => p.ruta === 'big-data')?.ruta ?? proyectos[0]?.ruta ?? '';
      })
      .catch((excepcion) => (error = mensaje(excepcion)));
  });

  // Al elegir un proyecto, o cambiar el idioma, se piden su estado y su ruta de lectura
  $effect(() => {
    if (!proyecto || !nombre) return;
    const elegido = proyecto;
    const pregunta = sesion.t.preguntaEstado(nombre);
    untrack(() => cargar(elegido, pregunta));
  });

  function cargar(elegido: string, pregunta: string) {
    estado = { id: siguienteId++, pregunta, estado: 'buscando', texto: '', aviso: null, final: null, error: '' };
    responder(estado, { proyectos: [elegido], tipos: [], idiomas: [] }, 'estado-proyecto');

    lectura = null;
    error = '';
    api
      .rutaDeLectura(elegido)
      .then((ruta) => {
        if (proyecto === elegido) lectura = ruta;
      })
      .catch((excepcion) => (error = mensaje(excepcion)));
  }

  function mensaje(excepcion: unknown): string {
    return excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
  }
</script>

<div class="mx-auto max-w-7xl px-4 pt-6 pb-16 md:px-8">
  <div class="flex flex-wrap items-end justify-between gap-6">
    <div class="max-w-2xl">
      <h1 class="entra-resorte text-4xl leading-none font-extrabold md:text-5xl">{sesion.t.proyectosTitulo}</h1>
      <p class="entra-resorte mt-4 text-lg text-muted-foreground" style:--i="1">{sesion.t.proyectosExplicacion}</p>
    </div>
    <div class="entra-resorte w-full space-y-2 sm:w-72" style:--i="2">
      <Label for="proyecto" class="text-base font-semibold">{sesion.t.proyecto}</Label>
      <Select.Root type="single" bind:value={proyecto}>
        <Select.Trigger id="proyecto" class="w-full">{nombre}</Select.Trigger>
        <Select.Content>
          {#each proyectos as opcion (opcion.ruta)}
            <Select.Item value={opcion.ruta} label={opcion.nombre} />
          {/each}
        </Select.Content>
      </Select.Root>
    </div>
  </div>

  {#if error}
    <p class="entra-resorte mt-8 rounded-sm bg-destructive/12 px-4 py-3" role="alert"><b class="text-destructive">{sesion.t.etiquetaError}:</b> {error}</p>
  {/if}

  <div class="mt-10 grid gap-10 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] lg:gap-12">
    <section class="min-w-0 space-y-4" aria-labelledby="titulo-estado">
      <div>
        <h2 id="titulo-estado" class="text-sm font-semibold tracking-wide text-muted-foreground uppercase">{sesion.t.estadoTitulo}</h2>
        <p class="mt-1 text-sm text-muted-foreground">{sesion.t.notaEstado}</p>
      </div>
      {#if estado}
        {#key estado.id}<Respuesta consulta={estado} />{/key}
      {/if}
    </section>

    <section class="min-w-0 space-y-4" aria-labelledby="titulo-lectura">
      <div>
        <h2 id="titulo-lectura" class="text-sm font-semibold tracking-wide text-muted-foreground uppercase">{sesion.t.rutaTitulo}</h2>
        <p class="mt-1 text-sm text-muted-foreground">{sesion.t.rutaExplicacion}</p>
      </div>

      {#if !lectura && !error}
        <div class="space-y-3 rounded-xl bg-card p-5 md:p-7" aria-busy="true">
          <p class="text-muted-foreground">{sesion.t.cargando}</p>
          {#each [0, 1, 2, 3] as fila (fila)}
            <Skeleton class="h-12 w-full rounded-lg" />
          {/each}
        </div>
      {:else if lectura}
        {#if !lectura.justificada && lectura.documentos.length > 0}
          <p class="entra-resorte rounded-md bg-warning px-4 py-3 text-sm text-warning-foreground" role="note">{sesion.t.rutaSinJustificacion}</p>
        {/if}
        {#if lectura.documentos.length === 0}
          <p class="entra-resorte rounded-xl bg-card p-6 text-muted-foreground">{sesion.t.rutaVacia}</p>
        {:else}
          <ol class="space-y-2">
            {#each lectura.documentos as paso, i (paso.documento_id)}
              <li class="entra-resorte flex gap-4 rounded-lg bg-card p-4 md:p-5" style:--i={i}>
                <span class="grid size-9 shrink-0 place-items-center rounded-full bg-resalte font-mono text-sm font-bold text-resalte-foreground" aria-hidden="true">{paso.paso}</span>
                <div class="min-w-0 flex-1 space-y-1">
                  <div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
                    <h3 class="font-sans text-base font-semibold tracking-normal">{paso.titulo}</h3>
                    <span class="rounded-full bg-muted px-2.5 py-0.5 text-xs font-medium text-muted-foreground">{paso.tipo ? (sesion.t.tipos[paso.tipo] ?? paso.tipo) : sesion.t.sinTipo}</span>
                  </div>
                  {#if paso.justificacion}<p>{paso.justificacion}</p>{/if}
                  <p class="font-mono text-xs break-words text-muted-foreground select-text">
                    {paso.ruta} · {paso.fecha_modificacion}{#if paso.citas > 0}&nbsp;· {sesion.t.citado(paso.citas)}{/if}
                  </p>
                  <Button variant="ghost" size="sm" class="-ml-3.5" href={paso.enlace} target="_blank" rel="noreferrer">{sesion.t.abrirEnGitlab} ↗</Button>
                </div>
              </li>
            {/each}
          </ol>
        {/if}
      {/if}
    </section>
  </div>
</div>

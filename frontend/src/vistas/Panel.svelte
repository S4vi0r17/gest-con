<!-- Panel del administrador (RF10): métricas, vacíos de conocimiento, indexación, secretos y reportes. -->
<script lang="ts">
  import { Button } from '$lib/components/ui/button';
  import { Skeleton } from '$lib/components/ui/skeleton';
  import Vacio from '../componentes/Vacio.svelte';
  import { api, ErrorApi, type EstadoIndexacion, type Hallazgo, type Indicadores, type Metricas, type Proyecto, type Reporte, type Vacio as TipoVacio } from '../lib/api';
  import { sesion } from '../lib/sesion.svelte';

  let metricas = $state<Metricas | null>(null);
  let vacios = $state<TipoVacio[] | null>(null);
  let indexacion = $state<EstadoIndexacion | null>(null);
  let hallazgos = $state<Hallazgo[] | null>(null);
  let reportes = $state<Reporte[] | null>(null);
  let proyectos = $state<Proyecto[]>([]);
  let error = $state('');
  let reindexando = $state(false);
  let reindexado = $state('');

  $effect(() => {
    cargar();
  });

  async function cargar() {
    error = '';
    try {
      [metricas, vacios, indexacion, hallazgos, reportes, proyectos] = await Promise.all([
        api.panel.metricas(),
        api.panel.vacios(),
        api.panel.estado(),
        api.panel.hallazgos(),
        api.panel.reportes(),
        api.proyectos().then((lista) => lista.filter((p) => p.ruta !== 'glosario')),
      ]);
    } catch (excepcion) {
      error = mensaje(excepcion);
    }
  }

  async function reindexar() {
    reindexando = true;
    reindexado = '';
    try {
      const resumen = await api.panel.reindexar();
      reindexado = sesion.t.reindexado(resumen.documentos_cambiados ?? 0);
      await cargar();
    } catch (excepcion) {
      error = mensaje(excepcion);
    } finally {
      reindexando = false;
    }
  }

  function mensaje(excepcion: unknown): string {
    return excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
  }

  const numero = (valor: number, decimales = 0) => valor.toLocaleString(sesion.idioma, { maximumFractionDigits: decimales });
  const porcentaje = (valor: number | null) => (valor === null ? sesion.t.sinDato : `${numero(valor * 100, 1)} %`);
  const segundos = (ms: number | null) => (ms === null ? sesion.t.sinDato : `${numero(ms / 1000, 1)} s`);
  const fecha = (iso: string) => new Date(iso).toLocaleString(sesion.idioma, { dateStyle: 'medium', timeStyle: 'short' });

  function tarjetas(total: Indicadores) {
    return [
      { titulo: sesion.t.mConsultas, valor: numero(total.consultas), nota: total.errores > 0 ? `${numero(total.errores)} ${sesion.t.mErrores.toLowerCase()}` : '' },
      { titulo: sesion.t.mLatencia, valor: segundos(total.latencia_p95_ms), nota: '' },
      { titulo: sesion.t.mEvidencia, valor: porcentaje(total.con_evidencia), nota: '' },
      { titulo: sesion.t.mValoracion, valor: total.valoracion === null ? sesion.t.sinDato : `${numero(total.valoracion, 1)} / 5`, nota: sesion.t.deValoraciones(total.valoraciones) },
      { titulo: sesion.t.mCitas, valor: porcentaje(total.citas_validas), nota: '' },
    ];
  }

  const columna = 'px-4 py-3 font-medium whitespace-nowrap';
  const celda = 'px-4 py-3 align-top';
  const cifra = 'px-4 py-3 text-right font-mono align-top';
</script>

{#snippet titulo(texto: string, explicacion: string)}
  <div class="max-w-3xl">
    <h2 class="text-2xl font-bold md:text-3xl">{texto}</h2>
    <p class="mt-1 text-muted-foreground">{explicacion}</p>
  </div>
{/snippet}

{#snippet cargando()}
  <div class="space-y-3" aria-busy="true">
    <Skeleton class="h-14 w-full rounded-lg" />
    <Skeleton class="h-14 w-10/12 rounded-lg" />
  </div>
{/snippet}

{#snippet vacia(texto: string)}
  <p class="rounded-lg bg-card p-5 text-muted-foreground">{texto}</p>
{/snippet}

<div class="mx-auto max-w-7xl space-y-14 px-4 pt-6 pb-16 md:px-8">
  <div class="flex flex-wrap items-end justify-between gap-6">
    <div class="max-w-2xl">
      <h1 class="entra-resorte text-4xl leading-none font-extrabold md:text-5xl">{sesion.t.panelTitulo}</h1>
      <p class="entra-resorte mt-4 text-lg text-muted-foreground" style:--i="1">{sesion.t.panelExplicacion}</p>
    </div>
    <div class="entra-resorte flex flex-col items-start gap-2 sm:items-end" style:--i="2">
      <Button onclick={reindexar} disabled={reindexando}>{reindexando ? sesion.t.reindexando : sesion.t.reindexar}</Button>
      {#if reindexado}<p class="entra-resorte text-sm text-muted-foreground" role="status">{reindexado}</p>{/if}
    </div>
  </div>

  {#if error}
    <p class="entra-resorte rounded-sm bg-destructive/12 px-4 py-3" role="alert"><b class="text-destructive">{sesion.t.etiquetaError}:</b> {error}</p>
  {/if}

  <section class="space-y-5" aria-label={sesion.t.metricasTitulo}>
    {@render titulo(sesion.t.metricasTitulo, sesion.t.metricasExplicacion)}
    {#if metricas}
      <ul class="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-5">
        {#each tarjetas(metricas.total) as tarjeta, i (tarjeta.titulo)}
          <li class="entra-resorte rounded-lg bg-card p-5" style:--i={i}>
            <p class="text-sm text-muted-foreground">{tarjeta.titulo}</p>
            <p class="mt-2 font-mono text-3xl font-semibold tracking-tight">{tarjeta.valor}</p>
            {#if tarjeta.nota}<p class="mt-1 text-xs text-muted-foreground">{tarjeta.nota}</p>{/if}
          </li>
        {/each}
      </ul>
      {#if metricas.por_idioma.length > 0}
        <div class="entra-resorte overflow-x-auto rounded-lg bg-card [scrollbar-width:none]">
          <table class="w-full text-sm">
            <thead class="text-left text-muted-foreground">
              <tr>
                <th class={columna}>{sesion.t.idioma}</th>
                <th class="{columna} text-right">{sesion.t.mConsultas}</th>
                <th class="{columna} text-right">{sesion.t.mLatencia}</th>
                <th class="{columna} text-right">{sesion.t.mEvidencia}</th>
                <th class="{columna} text-right">{sesion.t.mValoracion}</th>
                <th class="{columna} text-right">{sesion.t.mCitas}</th>
              </tr>
            </thead>
            <tbody>
              {#each metricas.por_idioma as fila (fila.idioma)}
                <tr class="border-t border-border">
                  <td class={celda}>{sesion.t.idiomas[fila.idioma ?? ''] ?? sesion.t.sinDato}</td>
                  <td class={cifra}>{numero(fila.consultas)}</td>
                  <td class={cifra}>{segundos(fila.latencia_p95_ms)}</td>
                  <td class={cifra}>{porcentaje(fila.con_evidencia)}</td>
                  <td class={cifra}>{fila.valoracion === null ? sesion.t.sinDato : numero(fila.valoracion, 1)}</td>
                  <td class={cifra}>{porcentaje(fila.citas_validas)}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
      {/if}
    {:else if !error}
      {@render cargando()}
    {/if}
  </section>

  <section class="space-y-5" aria-label={sesion.t.vaciosTitulo}>
    {@render titulo(sesion.t.vaciosTitulo, sesion.t.vaciosExplicacion)}
    {#if vacios === null}
      {#if !error}{@render cargando()}{/if}
    {:else if vacios.length === 0}
      {@render vacia(sesion.t.vaciosNinguno)}
    {:else}
      <ul class="grid gap-3 lg:grid-cols-2">
        {#each vacios as vacio, i (vacio.id)}
          <Vacio {vacio} {proyectos} orden={i} />
        {/each}
      </ul>
    {/if}
  </section>

  <section class="space-y-5" aria-label={sesion.t.indexacionTitulo}>
    {@render titulo(sesion.t.indexacionTitulo, sesion.t.indexacionExplicacion)}
    {#if indexacion}
      <h3 class="font-sans text-base font-semibold tracking-normal">{sesion.t.ultimasEjecuciones}</h3>
      <div class="entra-resorte overflow-x-auto rounded-lg bg-card [scrollbar-width:none]">
        <table class="w-full text-sm">
          <thead class="text-left text-muted-foreground">
            <tr>
              <th class={columna}>{sesion.t.columnas.fecha}</th>
              <th class={columna}>{sesion.t.columnas.origen}</th>
              <th class={columna}>{sesion.t.columnas.estado}</th>
              <th class="{columna} text-right">{sesion.t.columnas.leidos}</th>
              <th class="{columna} text-right">{sesion.t.columnas.cambiados}</th>
              <th class="{columna} text-right">{sesion.t.columnas.excluidos}</th>
              <th class="{columna} text-right">{sesion.t.columnas.borrados}</th>
              <th class="{columna} text-right">{sesion.t.columnas.fragmentos}</th>
              <th class="{columna} text-right">{sesion.t.columnas.hallazgos}</th>
              <th class="{columna} text-right">{sesion.t.columnas.duracion}</th>
            </tr>
          </thead>
          <tbody>
            {#each indexacion.ejecuciones as ejecucion (ejecucion.id)}
              <tr class="border-t border-border">
                <td class="{celda} font-mono whitespace-nowrap">{fecha(ejecucion.inicio)}</td>
                <td class={celda}>{sesion.t.origenes[ejecucion.origen] ?? ejecucion.origen}</td>
                <td class="{celda} {ejecucion.estado === 'error' ? 'text-destructive' : ''}" title={ejecucion.error ?? undefined}>{sesion.t.estados[ejecucion.estado] ?? ejecucion.estado}</td>
                <td class={cifra}>{ejecucion.documentos_leidos}</td>
                <td class={cifra}>{ejecucion.documentos_cambiados}</td>
                <td class={cifra}>{ejecucion.documentos_excluidos}</td>
                <td class={cifra}>{ejecucion.documentos_borrados}</td>
                <td class={cifra}>{ejecucion.fragmentos_creados}</td>
                <td class={cifra}>{ejecucion.hallazgos}</td>
                <td class={cifra}>{segundos(ejecucion.duracion_ms)}</td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>

      <h3 class="pt-2 font-sans text-base font-semibold tracking-normal">{sesion.t.porProyecto}</h3>
      <div class="entra-resorte overflow-x-auto rounded-lg bg-card [scrollbar-width:none]">
        <table class="w-full text-sm">
          <thead class="text-left text-muted-foreground">
            <tr>
              <th class={columna}>{sesion.t.columnas.proyecto}</th>
              <th class={columna}>{sesion.t.columnas.lider}</th>
              <th class="{columna} text-right">{sesion.t.columnas.vigentes}</th>
              <th class="{columna} text-right">{sesion.t.columnas.excluidos}</th>
              <th class="{columna} text-right">{sesion.t.columnas.fragmentos}</th>
            </tr>
          </thead>
          <tbody>
            {#each indexacion.proyectos as fila (fila.ruta)}
              <tr class="border-t border-border">
                <td class={celda}>{fila.nombre}</td>
                <td class="{celda} font-mono">{fila.lider}</td>
                <td class={cifra}>{fila.vigentes}</td>
                <td class={cifra}>{fila.excluidos}</td>
                <td class={cifra}>{fila.fragmentos}</td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>
    {:else if !error}
      {@render cargando()}
    {/if}
  </section>

  <section class="space-y-5" aria-label={sesion.t.hallazgosTitulo}>
    {@render titulo(sesion.t.hallazgosTitulo, sesion.t.hallazgosExplicacion)}
    {#if hallazgos === null}
      {#if !error}{@render cargando()}{/if}
    {:else if hallazgos.length === 0}
      {@render vacia(sesion.t.hallazgosNinguno)}
    {:else}
      <div class="entra-resorte overflow-x-auto rounded-lg bg-card [scrollbar-width:none]">
        <table class="w-full text-sm">
          <thead class="text-left text-muted-foreground">
            <tr>
              <th class={columna}>{sesion.t.columnas.documento}</th>
              <th class="{columna} text-right">{sesion.t.columnas.linea}</th>
              <th class={columna}>{sesion.t.columnas.tipo}</th>
              <th class={columna}>{sesion.t.columnas.avisado}</th>
              <th class={columna}>{sesion.t.columnas.estado}</th>
            </tr>
          </thead>
          <tbody>
            {#each hallazgos as hallazgo (hallazgo.id)}
              <tr class="border-t border-border">
                <td class={celda}>
                  <span class="block">{hallazgo.proyecto}</span>
                  <span class="block font-mono text-xs text-muted-foreground select-text">{hallazgo.documento}</span>
                </td>
                <td class={cifra}>{hallazgo.linea ?? sesion.t.sinDato}</td>
                <td class={celda}>{sesion.t.tiposSecreto[hallazgo.tipo] ?? hallazgo.tipo}</td>
                <td class="{celda} font-mono">{hallazgo.notificado_a}</td>
                <td class={celda}>{sesion.t.estados[hallazgo.estado] ?? hallazgo.estado}</td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>
    {/if}
  </section>

  <section class="space-y-5" aria-label={sesion.t.reportesTitulo}>
    {@render titulo(sesion.t.reportesTitulo, sesion.t.reportesExplicacion)}
    {#if reportes === null}
      {#if !error}{@render cargando()}{/if}
    {:else if reportes.length === 0}
      {@render vacia(sesion.t.reportesNinguno)}
    {:else}
      <ul class="grid gap-3 lg:grid-cols-2">
        {#each reportes as reporte, i (reporte.id)}
          <li class="entra-resorte space-y-1 rounded-lg bg-card p-5" style:--i={i}>
            <div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
              <p class="font-semibold">{reporte.titulo}</p>
              <span class="rounded-full bg-muted px-2.5 py-0.5 text-xs font-medium text-muted-foreground">{sesion.t.estados[reporte.estado] ?? reporte.estado}</span>
            </div>
            <p class="font-mono text-xs break-words text-muted-foreground select-text">{reporte.proyecto} / {reporte.documento}</p>
            <p class={reporte.motivo ? '' : 'text-muted-foreground'}>{reporte.motivo ?? sesion.t.sinMotivo}</p>
            <p class="text-sm text-muted-foreground">
              {sesion.t.columnas.reportadoPor} <span class="font-mono">{reporte.usuario ?? sesion.t.sinDato}</span> · <time class="font-mono" datetime={reporte.creado_en}>{fecha(reporte.creado_en)}</time>
            </p>
          </li>
        {/each}
      </ul>
    {/if}
  </section>
</div>

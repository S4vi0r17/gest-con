<!-- Editor del ciclo SECI: el ingeniero completa los [COMPLETAR: …] del borrador, lo ve y lo publica.
     Se guarda solo: al dejar de escribir y al salir de la pantalla. -->
<script lang="ts">
  import { onDestroy } from 'svelte';

  import { Button } from '$lib/components/ui/button';
  import { Skeleton } from '$lib/components/ui/skeleton';
  import { api, ErrorApi, type Borrador, type Publicacion } from '../lib/api';
  import { aHtml } from '../lib/markdown';
  import { ir, ruta } from '../lib/ruta.svelte';
  import { sesion } from '../lib/sesion.svelte';

  let { id }: { id: number } = $props();

  const MARCADOR = '[COMPLETAR';
  const ESPERA_GUARDADO_MS = 1500;
  const ENCABEZADO = /^---\n([\s\S]*?)\n---\n/;

  let borrador = $state<Borrador | null>(null);
  let contenido = $state('');
  let guardadoComo = $state('');
  let guardado = $state<'listo' | 'guardando' | 'guardado' | 'error'>('listo');
  let horaGuardado = $state('');
  let publicando = $state(false);
  let publicacion = $state<Publicacion | null>(null);
  let error = $state('');
  let editor = $state<HTMLTextAreaElement | null>(null);
  let enVuelo: Promise<boolean> | null = null;

  const editable = $derived(borrador?.estado === 'borrador' && !publicacion);
  const marcadores = $derived(contenido.split(MARCADOR).length - 1);
  const cambios = $derived(contenido !== guardadoComo);
  const sinMarcadoresDeLaIa = ruta.parametros.aviso === 'sin-marcadores';
  // El encabezado YAML va aparte de la vista previa, como metadatos: así su marcador también se ve
  const metadatos = $derived(
    (ENCABEZADO.exec(contenido)?.[1] ?? '')
      .split('\n')
      .filter((linea) => linea.includes(':'))
      .map((linea) => [linea.slice(0, linea.indexOf(':')).trim(), linea.slice(linea.indexOf(':') + 1).trim().replace(/^'|'$/g, '')]),
  );
  const vistaPrevia = $derived(
    aHtml(contenido.replace(ENCABEZADO, '')).replace(/\[COMPLETAR:([^\]]*)\]/g, '<mark class="rounded-[6px] bg-warning px-1 text-warning-foreground">[COMPLETAR:$1]</mark>'),
  );
  // El publicado recién o el que se abre otra vez se muestran igual
  const resultado = $derived<Publicacion | null>(
    publicacion ??
      (borrador?.estado === 'publicado' && borrador.documento && borrador.enlace
        ? { documento_id: 0, proyecto: borrador.proyecto, ruta: borrador.documento, enlace: borrador.enlace, pregunta: borrador.pregunta }
        : null),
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

  // Guardado automático: un momento después de la última tecla
  $effect(() => {
    if (!editable || contenido === guardadoComo) return;
    const temporizador = setTimeout(guardar, ESPERA_GUARDADO_MS);
    return () => clearTimeout(temporizador);
  });

  // Al cerrar la pestaña o salir de la pantalla, lo que falte se guarda igual
  function guardarAlSalir() {
    if (editable && cambios) api.guardarBorrador(id, contenido, true).catch(() => {});
  }
  $effect(() => {
    window.addEventListener('pagehide', guardarAlSalir);
    return () => window.removeEventListener('pagehide', guardarAlSalir);
  });
  onDestroy(guardarAlSalir);

  function guardar(): Promise<boolean> {
    // Uno a la vez: si ya hay un envío, se espera y se guarda lo último
    if (enVuelo) return enVuelo.then(() => (contenido === guardadoComo ? true : guardar()));
    const enviado = contenido;
    guardado = 'guardando';
    enVuelo = api
      .guardarBorrador(id, enviado)
      .then(() => {
        guardadoComo = enviado;
        horaGuardado = new Date().toLocaleTimeString(sesion.idioma, { hour: '2-digit', minute: '2-digit' });
        guardado = 'guardado';
        error = '';
        return true;
      })
      .catch((excepcion) => {
        error = mensaje(excepcion);
        guardado = 'error';
        return false;
      })
      .finally(() => (enVuelo = null));
    return enVuelo;
  }

  async function publicar() {
    publicando = true;
    error = '';
    try {
      if (cambios && !(await guardar())) return;
      publicacion = await api.publicarBorrador(id);
    } catch (excepcion) {
      error = mensaje(excepcion);
    } finally {
      publicando = false;
    }
  }

  /** Selecciona el próximo marcador en el texto, desde donde está el cursor; al final, vuelve al primero. */
  function irAlSiguiente() {
    if (!editor) return;
    const desde = contenido.indexOf(MARCADOR, editor.selectionEnd);
    const inicio = desde === -1 ? contenido.indexOf(MARCADOR) : desde;
    if (inicio === -1) return;
    const cierre = contenido.indexOf(']', inicio);
    editor.focus();
    editor.setSelectionRange(inicio, cierre === -1 ? inicio + MARCADOR.length : cierre + 1);
    editor.scrollTop = altoHasta(editor, inicio) - editor.clientHeight / 3;
  }

  /** Alto del texto hasta una posición, con los mismos saltos de línea: el navegador no lleva la vista a la selección. */
  function altoHasta(campo: HTMLTextAreaElement, posicion: number): number {
    const espejo = campo.cloneNode() as HTMLTextAreaElement;
    Object.assign(espejo.style, { position: 'absolute', visibility: 'hidden', width: `${campo.clientWidth}px`, height: '0', minHeight: '0' });
    espejo.value = campo.value.slice(0, posicion);
    document.body.append(espejo);
    const alto = espejo.scrollHeight;
    espejo.remove();
    return alto;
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
      {#if editable}<p class="pt-2 text-muted-foreground">{sesion.t.borradorExplicacion}</p>{/if}
    </div>

    {#if sinMarcadoresDeLaIa && editable}
      <p class="entra-resorte mt-6 rounded-md bg-warning px-4 py-3 text-warning-foreground" role="note">{sesion.t.avisoSinMarcadores}</p>
    {/if}

    {#if resultado}
      <section class="entra-resorte mt-8 space-y-2 rounded-xl bg-card p-6 md:p-8" role="status">
        <p class="text-2xl font-bold">{sesion.t.publicado}</p>
        <p class="font-mono text-sm break-words">{resultado.proyecto} / {resultado.ruta}</p>
        <p class="text-muted-foreground">{sesion.t.publicadoExplicacion}</p>
        <div class="flex flex-wrap gap-2 pt-2">
          <Button onclick={() => ir(`/preguntar?pregunta=${encodeURIComponent(resultado.pregunta)}`)}>{sesion.t.preguntarDeNuevo} →</Button>
          <Button variant="ghost" href={resultado.enlace} target="_blank" rel="noreferrer">{sesion.t.abrirEnGitlab} ↗</Button>
        </div>
      </section>
    {:else if !editable}
      <p class="entra-resorte mt-8 rounded-lg bg-card p-5 text-muted-foreground">{sesion.t.documentoRetirado}</p>
    {:else}
      <!-- En pantallas anchas, los dos paneles tienen el alto de la pantalla y se desplazan por separado -->
      <div class="entra-resorte mt-8 grid gap-6 lg:h-[calc(100dvh-9rem)] lg:min-h-[28rem] lg:grid-cols-2" style:--i="2">
        <label class="flex min-h-0 min-w-0 flex-col gap-2">
          <span class="text-sm font-semibold tracking-wide text-muted-foreground uppercase">{sesion.t.editor}</span>
          <textarea
            bind:this={editor}
            bind:value={contenido}
            spellcheck="false"
            class="min-h-[28rem] flex-1 resize-y rounded-xl bg-card p-5 font-mono text-sm leading-relaxed ring-[1.5px] ring-input outline-none focus:ring-2 focus:ring-ring lg:min-h-0 lg:resize-none"
          ></textarea>
        </label>
        <section class="flex min-h-0 min-w-0 flex-col gap-2" aria-label={sesion.t.vistaPrevia}>
          <span class="text-sm font-semibold tracking-wide text-muted-foreground uppercase">{sesion.t.vistaPrevia}</span>
          <div class="min-h-0 flex-1 space-y-5 overflow-auto rounded-xl bg-card p-5 md:p-7">
            {#if metadatos.length > 0}
              <dl class="flex flex-wrap gap-2 text-xs">
                {#each metadatos as [clave, valor] (clave)}
                  <div class="flex gap-1.5 rounded-full px-3 py-1 {valor.includes(MARCADOR) ? 'bg-warning text-warning-foreground' : 'bg-muted text-muted-foreground'}">
                    <dt>{clave}</dt>
                    <dd class="font-mono">{valor || sesion.t.sinDato}</dd>
                  </div>
                {/each}
              </dl>
            {/if}
            <div class="prosa">{@html vistaPrevia}</div>
          </div>
        </section>
      </div>

      {#if error}
        <p class="entra-resorte mt-6 flex flex-wrap items-center gap-x-3 rounded-sm bg-destructive/12 px-4 py-2" role="alert">
          <span><b class="text-destructive">{sesion.t.etiquetaError}:</b> {error}</span>
          {#if guardado === 'error'}<Button variant="ghost" size="sm" onclick={guardar}>{sesion.t.reintentar}</Button>{/if}
        </p>
      {/if}

      <!-- Fija abajo solo en el celular, donde el borrador es largo; opaca, para que nada se vea a través.
           En pantallas anchas va debajo de los paneles, que ya se desplazan solos -->
      <div class="sticky bottom-0 mt-6 flex flex-wrap items-center justify-between gap-4 border-t border-border bg-background py-4 lg:static lg:border-t-0">
        <div class="flex flex-wrap items-center gap-x-4 gap-y-2 text-sm">
          {#if marcadores > 0}
            <button type="button" class="presionable min-h-9 rounded-full bg-warning px-4 font-medium text-warning-foreground" onclick={irAlSiguiente}>
              {sesion.t.quedan(marcadores)} · {sesion.t.irAlSiguiente} →
            </button>
          {:else}
            <span class="text-muted-foreground">{sesion.t.quedan(0)}</span>
          {/if}
          <span class="text-muted-foreground" role="status">
            {#if guardado === 'guardando'}{sesion.t.guardando}{:else if guardado === 'guardado' && !cambios}{sesion.t.guardadoA(horaGuardado)}{:else if guardado !== 'error'}{sesion.t.seGuardaSolo}{/if}
          </span>
        </div>
        <Button onclick={publicar} disabled={marcadores > 0 || publicando}>{publicando ? sesion.t.publicando : sesion.t.publicar}</Button>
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

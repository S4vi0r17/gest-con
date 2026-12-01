<!-- Editor del ciclo SECI: el ingeniero completa los [COMPLETAR: …] del borrador, lo ve y lo publica.
     Se guarda solo: al dejar de escribir y al salir de la pantalla. -->
<script lang="ts">
  import Listo from '@lucide/svelte/icons/check';
  import { onDestroy } from 'svelte';

  import { Button } from '$lib/components/ui/button';
  import { Skeleton } from '$lib/components/ui/skeleton';
  import { api, ErrorApi, type Borrador, type Publicacion } from '../lib/api';
  import { aHtml } from '../lib/markdown';
  import { ir, ruta } from '../lib/ruta.svelte';
  import { sesion } from '../lib/sesion.svelte';
  import { conTransicion } from '../lib/transicion';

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
  let marcadoresIniciales = $state(0);
  let editor = $state<HTMLTextAreaElement | null>(null);
  let vista = $state<HTMLElement | null>(null);
  let botonPublicar = $state<HTMLElement | null>(null);
  let enVuelo: Promise<boolean> | null = null;

  const editable = $derived(borrador?.estado === 'borrador' && !publicacion);
  const marcadores = $derived(contenido.split(MARCADOR).length - 1);
  // Si el ingeniero agrega marcadores, el total crece con ellos
  const total = $derived(Math.max(marcadoresIniciales, marcadores));
  const completados = $derived(total - marcadores);
  const listo = $derived(marcadores === 0);
  const cambios = $derived(contenido !== guardadoComo);
  const sinMarcadoresDeLaIa = ruta.parametros.aviso === 'sin-marcadores';
  // El encabezado YAML va aparte de la vista previa, como metadatos: así su marcador también se ve
  const metadatos = $derived(
    (ENCABEZADO.exec(contenido)?.[1] ?? '')
      .split('\n')
      .filter((linea) => linea.includes(':'))
      .map((linea) => [linea.slice(0, linea.indexOf(':')).trim(), linea.slice(linea.indexOf(':') + 1).trim().replace(/^'|'$/g, '')]),
  );
  // Cada marcador lleva su número de orden: «ir al siguiente» lo encuentra en la vista previa
  const vistaPrevia = $derived.by(() => {
    let orden = 0;
    return aHtml(contenido.replace(ENCABEZADO, '')).replace(
      /\[COMPLETAR:([^\]]*)\]/g,
      (_, texto) => `<mark data-marcador="${orden++}" class="box-decoration-clone rounded-[6px] bg-warning px-1 text-warning-foreground">[COMPLETAR:${texto}]</mark>`,
    );
  });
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
        marcadoresIniciales = datos.marcadores;
      })
      .catch((excepcion) => (error = mensaje(excepcion)));
  });

  // Guardado automático: un momento después de la última tecla
  $effect(() => {
    if (!editable || contenido === guardadoComo) return;
    const temporizador = setTimeout(guardar, ESPERA_GUARDADO_MS);
    return () => clearTimeout(temporizador);
  });

  // Al completar el último marcador, «Publicar» late una vez: ya se puede
  $effect(() => {
    if (listo && botonPublicar && marcadoresIniciales > 0) latir(botonPublicar);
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
      const publicado = await api.publicarBorrador(id);
      // Cambia como una pantalla: el editor se va y la tarjeta de publicado sube con resorte
      await conTransicion(() => (publicacion = publicado));
    } catch (excepcion) {
      error = mensaje(excepcion);
    } finally {
      publicando = false;
    }
  }

  /** Selecciona el próximo marcador desde el cursor (al final, vuelve al primero), lo lleva a la vista y lo hace latir. */
  function irAlSiguiente() {
    if (!editor) return;
    const desde = contenido.indexOf(MARCADOR, editor.selectionEnd);
    const inicio = desde === -1 ? contenido.indexOf(MARCADOR) : desde;
    if (inicio === -1) return;
    const cierre = contenido.indexOf(']', inicio);
    // El foco no desplaza la página: el botón tiene que quedar donde está para seguir saltando
    editor.focus({ preventScroll: true });
    editor.setSelectionRange(inicio, cierre === -1 ? inicio + MARCADOR.length : cierre + 1);
    const alto = altoHasta(editor, inicio);

    const inicioCuerpo = ENCABEZADO.exec(contenido)?.[0].length ?? 0;
    const orden = contenido.slice(inicioCuerpo, inicio).split(MARCADOR).length - 1;
    const marca = vista?.querySelector<HTMLElement>(inicio < inicioCuerpo ? '[data-marcador="encabezado"]' : `[data-marcador="${orden}"]`);

    if (editor.scrollHeight > editor.clientHeight) {
      // Pantalla ancha: se desplazan las dos ventanas por dentro, al tercio de su alto
      editor.scrollTop = alto - editor.clientHeight / 3;
      if (vista && marca) vista.scrollTop = marca.offsetTop - vista.clientHeight / 3;
    } else {
      // Celular: crecen con su contenido, así que se desplaza la página
      const suave = !matchMedia('(prefers-reduced-motion: reduce)').matches;
      const arriba = editor.getBoundingClientRect().top + window.scrollY + alto;
      window.scrollTo({ top: arriba - innerHeight / 3, behavior: suave ? 'smooth' : 'instant' });
    }
    if (marca) latir(marca);
  }

  /** Alto del texto hasta una posición, con los mismos saltos de línea: el navegador no lleva la vista a la selección. */
  function altoHasta(campo: HTMLTextAreaElement, posicion: number): number {
    const espejo = campo.cloneNode() as HTMLTextAreaElement;
    Object.assign(espejo.style, { position: 'absolute', visibility: 'hidden', width: `${campo.clientWidth}px`, height: '0', minHeight: '0', fieldSizing: 'fixed' });
    espejo.value = campo.value.slice(0, posicion);
    document.body.append(espejo);
    const alto = espejo.scrollHeight;
    espejo.remove();
    return alto;
  }

  /** Repite el latido aunque el elemento ya haya latido antes. */
  function latir(elemento: HTMLElement) {
    elemento.classList.remove('latiendo');
    void elemento.offsetWidth;
    elemento.classList.add('latiendo');
  }

  function mensaje(excepcion: unknown): string {
    return excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
  }
</script>

<div class="mx-auto max-w-7xl px-4 pt-6 pb-16 md:px-8">
  <Button variant="ghost" size="sm" class="-ml-3.5" href="/panel">← {sesion.t.volverPanel}</Button>

  {#if borrador}
    <!-- La pregunta es el título, como en Preguntar: el borrador existe para responderla -->
    <header class="mt-3 max-w-4xl space-y-3">
      <p class="entra-resorte text-sm font-semibold tracking-wide text-muted-foreground uppercase">{sesion.t.borradorPara(borrador.proyecto_nombre)}</p>
      <h1 class="entra-resorte text-3xl leading-[1.08] font-bold md:text-4xl" style:--i="1">{borrador.pregunta}</h1>
      {#if editable}<p class="entra-resorte text-lg text-muted-foreground" style:--i="2">{sesion.t.borradorExplicacion}</p>{/if}
    </header>

    {#if sinMarcadoresDeLaIa && editable}
      <p class="entra-resorte mt-6 rounded-md bg-warning px-4 py-3 text-warning-foreground" role="note">{sesion.t.avisoSinMarcadores}</p>
    {/if}

    {#if resultado}
      <section class="mt-10 flex flex-col items-start gap-3 rounded-xl bg-card p-6 md:p-10" role="status">
        <span class="salta grid size-14 place-items-center rounded-full bg-resalte text-resalte-foreground" aria-hidden="true"><Listo class="size-7" strokeWidth={2.5} /></span>
        <h2 class="entra-resorte pt-2 text-3xl font-bold" style:--i="1">{sesion.t.publicado}</h2>
        <p class="entra-resorte font-mono text-sm break-words select-text" style:--i="2">{resultado.proyecto} / {resultado.ruta}</p>
        <p class="entra-resorte max-w-2xl text-lg text-muted-foreground" style:--i="3">{sesion.t.publicadoExplicacion}</p>
        <div class="entra-resorte flex flex-wrap gap-2 pt-3" style:--i="4">
          <Button onclick={() => ir(`/preguntar?pregunta=${encodeURIComponent(resultado.pregunta)}`)}>{sesion.t.preguntarDeNuevo} →</Button>
          <Button variant="ghost" href={resultado.enlace} target="_blank" rel="noreferrer">{sesion.t.abrirEnGitlab} ↗</Button>
        </div>
      </section>
    {:else if !editable}
      <p class="entra-resorte mt-8 rounded-lg bg-card p-5 text-muted-foreground">{sesion.t.documentoRetirado}</p>
    {:else}
      <!-- Herramientas arriba, quietas: en pantallas anchas los paneles se desplazan por dentro y nada pasa por debajo -->
      <section class="entra-resorte mt-8 flex flex-wrap items-center gap-x-6 gap-y-4 rounded-xl bg-card p-4 ring-1 ring-border md:p-5" style:--i="3" aria-label={sesion.t.avance}>
        <div class="min-w-56 flex-1 space-y-2.5">
          <div class="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
            {#if listo}
              <p class="flex items-center gap-2 font-semibold">
                <span class="salta grid size-6 place-items-center rounded-full bg-foreground text-background" aria-hidden="true"><Listo class="size-4" strokeWidth={3} /></span>
                {sesion.t.listoParaPublicar}
              </p>
            {:else}
              <p class="font-semibold">
                {#key completados}<span class="salta inline-block font-mono">{completados}</span>{/key}
                {sesion.t.de} <span class="font-mono">{total}</span>
                {sesion.t.completados}
              </p>
            {/if}
            <p class="text-sm text-muted-foreground" role="status">
              {#if guardado === 'guardando'}{sesion.t.guardando}{:else if guardado === 'guardado' && !cambios}{sesion.t.guardadoA(horaGuardado)}{:else if guardado !== 'error'}{sesion.t.seGuardaSolo}{/if}
            </p>
          </div>
          <div class="h-2 overflow-hidden rounded-full bg-muted" role="progressbar" aria-valuemin={0} aria-valuemax={total} aria-valuenow={completados} aria-label={sesion.t.avance}>
            <div class="h-full rounded-full bg-foreground transition-[width] duration-700 ease-(--ease-resorte)" style:width="{total ? (completados / total) * 100 : 100}%"></div>
          </div>
        </div>
        <div class="flex flex-wrap gap-2">
          {#if !listo}<Button variant="ghost" onclick={irAlSiguiente}>{sesion.t.irAlSiguiente} →</Button>{/if}
          <Button bind:ref={botonPublicar} onclick={publicar} disabled={!listo || publicando}>{publicando ? sesion.t.publicando : sesion.t.publicar}</Button>
        </div>
      </section>

      {#if error}
        <p class="entra-resorte mt-4 flex flex-wrap items-center gap-x-3 rounded-sm bg-destructive/12 px-4 py-2" role="alert">
          <span><b class="text-destructive">{sesion.t.etiquetaError}:</b> {error}</span>
          {#if guardado === 'error'}<Button variant="ghost" size="sm" onclick={guardar}>{sesion.t.reintentar}</Button>{/if}
        </p>
      {/if}

      <!-- En pantallas anchas, dos ventanas redondas del alto de la pantalla que se desplazan por dentro, sin barra
           visible. En el celular crecen con su contenido y se desplaza la página -->
      <div class="mt-6 grid gap-6 lg:h-[calc(100dvh-10rem)] lg:min-h-[24rem] lg:grid-cols-2">
        <label class="entra-resorte flex min-h-0 min-w-0 flex-col gap-2" style:--i="4">
          <span class="text-sm font-semibold tracking-wide text-muted-foreground uppercase">{sesion.t.editor}</span>
          <textarea
            bind:this={editor}
            bind:value={contenido}
            spellcheck="false"
            class="field-sizing-content min-h-[28rem] flex-1 resize-none rounded-xl bg-card p-5 font-mono text-sm leading-relaxed ring-[1.5px] ring-input outline-none [scrollbar-width:none] focus:ring-2 focus:ring-ring lg:field-sizing-fixed lg:min-h-0"
          ></textarea>
        </label>
        <section class="entra-resorte flex min-h-0 min-w-0 flex-col gap-2" style:--i="5" aria-label={sesion.t.vistaPrevia}>
          <span class="text-sm font-semibold tracking-wide text-muted-foreground uppercase">{sesion.t.vistaPrevia}</span>
          <div bind:this={vista} class="relative min-h-[28rem] flex-1 space-y-5 rounded-xl bg-card p-5 [scrollbar-width:none] md:p-7 lg:min-h-0 lg:overflow-auto">
            {#if metadatos.length > 0}
              <dl class="flex flex-wrap gap-2 text-xs">
                {#each metadatos as [clave, valor] (clave)}
                  {@const pendiente = valor.includes(MARCADOR)}
                  <div
                    data-marcador={pendiente ? 'encabezado' : undefined}
                    class="flex gap-1.5 rounded-full px-3 py-1 transition-colors duration-200 ease-(--ease-suave) {pendiente ? 'bg-warning text-warning-foreground' : 'bg-muted text-muted-foreground'}"
                  >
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
    {/if}
  {:else if error}
    <p class="entra-resorte mt-8 rounded-sm bg-destructive/12 px-4 py-3" role="alert"><b class="text-destructive">{sesion.t.etiquetaError}:</b> {error}</p>
  {:else}
    <div class="mt-6 space-y-4" aria-busy="true">
      <Skeleton class="h-4 w-40 rounded-full" />
      <Skeleton class="h-10 w-3/4 rounded-full" />
      <Skeleton class="h-20 w-full rounded-xl" />
      <div class="grid gap-6 lg:grid-cols-2">
        <Skeleton class="h-80 rounded-xl" />
        <Skeleton class="h-80 rounded-xl" />
      </div>
    </div>
  {/if}
</div>

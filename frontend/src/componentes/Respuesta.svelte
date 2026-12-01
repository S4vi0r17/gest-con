<!-- Una pregunta con su respuesta: texto con citas, fuentes, aviso de acceso restringido y valoración. -->
<script lang="ts" module>
  import { api, ErrorApi, type Aviso, type Filtros, type Modo, type RespuestaFinal } from '../lib/api';
  import { sesion } from '../lib/sesion.svelte';

  export type Consulta = {
    id: number;
    pregunta: string;
    estado: 'buscando' | 'escribiendo' | 'lista' | 'error';
    texto: string;
    aviso: Aviso | null;
    final: RespuestaFinal | null;
    error: string;
  };

  /** Hace la consulta en streaming y va llenando `consulta` con cada evento. Nunca lanza: el error queda en ella. */
  export async function responder(consulta: Consulta, filtros: Filtros, modo: Modo = 'normal'): Promise<void> {
    try {
      await api.preguntar(
        consulta.pregunta,
        filtros,
        ({ evento, datos }) => {
          if (evento === 'aviso') consulta.aviso = datos;
          if (evento === 'token') {
            consulta.estado = 'escribiendo';
            consulta.texto += datos.texto;
          }
          if (evento === 'final') {
            consulta.final = datos;
            consulta.texto = datos.respuesta;
            consulta.aviso = datos.aviso_restringido;
            consulta.estado = 'lista';
          }
          if (evento === 'error') {
            consulta.estado = 'error';
            consulta.error = datos.detail;
          }
        },
        modo,
      );
    } catch (excepcion) {
      consulta.estado = 'error';
      consulta.error = excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
    }
  }
</script>

<script lang="ts">
  import { Skeleton } from '$lib/components/ui/skeleton';
  import { aHtml } from '../lib/markdown';
  import Estrellas from './Estrellas.svelte';
  import Fuente, { seccionSinTitulo } from './Fuente.svelte';

  let { consulta }: { consulta: Consulta } = $props();

  let elegida = $state('');

  const fuentes = $derived(consulta.final?.fuentes ?? []);
  const fuenteAbierta = $derived(fuentes.find((f) => f.marca === elegida) ?? fuentes[0]);
  const sinEvidencia = $derived(consulta.final?.con_evidencia === false);
  const segundos = $derived(
    consulta.final ? (consulta.final.latencias.total_ms / 1000).toLocaleString(sesion.idioma, { maximumFractionDigits: 1 }) : '',
  );

  function irACita(evento: MouseEvent) {
    const marca = (evento.target as HTMLElement).closest<HTMLElement>('[data-cita]')?.dataset.cita;
    if (marca) elegida = marca;
  }
</script>

<article class="space-y-4">
  <h2 class="entra-resorte text-3xl leading-[1.08] font-bold md:text-4xl">{consulta.pregunta}</h2>

  <div class="entra-resorte space-y-5 rounded-xl bg-card p-5 md:p-7" style:--i="1">
    {#if consulta.estado === 'buscando'}
      <div class="space-y-3" aria-busy="true">
        <p class="text-muted-foreground">{sesion.t.buscando}</p>
        <Skeleton class="h-4 w-11/12 rounded-full" />
        <Skeleton class="h-4 w-8/12 rounded-full" />
      </div>
    {:else if consulta.estado === 'error'}
      <p class="entra-resorte rounded-sm bg-destructive/12 px-4 py-3" role="alert"><b class="text-destructive">{sesion.t.etiquetaError}:</b> {consulta.error}</p>
    {:else if sinEvidencia}
      <div class="entra-resorte flex gap-4">
        <span class="grid size-10 shrink-0 place-items-center rounded-full bg-muted font-mono text-muted-foreground" aria-hidden="true">∅</span>
        <div class="space-y-1">
          <p class="font-semibold">{sesion.t.sinEvidencia}</p>
          <p class="text-muted-foreground">{consulta.texto}</p>
        </div>
      </div>
    {:else}
      <!-- Las citas son botones dentro del texto: el clic se maneja aquí para no repetir un manejador por cita -->
      <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
      <div class="prosa" aria-live="polite" onclick={irACita}>
        {@html aHtml(consulta.texto)}{#if consulta.estado === 'escribiendo'}<span
            class="ml-1 inline-block h-4 w-2 animate-pulse rounded-[3px] bg-resalte align-middle"
          ></span>{/if}
      </div>
    {/if}

    {#if fuentes.length > 0}
      <div class="flex flex-wrap gap-2" role="group" aria-label={sesion.t.fuentes}>
        {#each fuentes as fuente, i (fuente.marca)}
          <button
            type="button"
            class="entra-resorte presionable flex min-w-0 items-center gap-2.5 rounded-full py-1.5 pr-4 pl-1.5 text-left text-sm {fuenteAbierta === fuente ? 'bg-accent' : 'bg-muted hover:bg-accent'}"
            style:--i={i}
            aria-pressed={fuenteAbierta === fuente}
            aria-label={`${sesion.t.verFuente} ${fuente.marca.slice(1)}: ${fuente.titulo}`}
            onclick={() => (elegida = fuente.marca)}
          >
            <span class="grid size-8 shrink-0 place-items-center rounded-full bg-resalte font-mono text-sm font-bold text-resalte-foreground">{fuente.marca.slice(1)}</span>
            <span class="min-w-0">
              <span class="block truncate font-semibold">{fuente.titulo}</span>
              <span class="block text-xs text-muted-foreground">
                <!-- Dos fuentes del mismo documento se distinguen por la sección; los autores están en la fuente abierta -->
                {#if seccionSinTitulo(fuente.seccion)}§ {seccionSinTitulo(fuente.seccion)}{:else}{fuente.autor_original} → {fuente.ultimo_editor}{/if}
                · <span class="font-mono">{fuente.fecha_modificacion}</span>
              </span>
            </span>
          </button>
        {/each}
      </div>
      {#if fuenteAbierta}
        {#key fuenteAbierta.marca}<Fuente fuente={fuenteAbierta} />{/key}
      {/if}
    {/if}

    {#if consulta.final}
      <div class="entra-resorte flex flex-wrap items-center justify-between gap-3 pt-1">
        {#if !sinEvidencia}<p class="text-sm text-muted-foreground">{consulta.final.etiqueta}</p>{/if}
        <div class="ml-auto flex flex-wrap items-center gap-4">
          <Estrellas respuestaId={consulta.final.respuesta_id} />
          <span class="font-mono text-xs text-muted-foreground">{segundos} s · {consulta.final.modelo}</span>
        </div>
      </div>
    {/if}
  </div>

  {#if consulta.aviso}
    <aside class="entra-resorte flex gap-3 rounded-md bg-warning px-4 py-3 text-warning-foreground" style:--i="2" role="note">
      <svg viewBox="0 0 16 16" class="mt-1 size-4 shrink-0" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
        <rect x="3" y="7" width="10" height="7" rx="2" />
        <path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2" />
      </svg>
      <p><b class="font-semibold">{sesion.t.accesoRestringido}:</b> {consulta.aviso.mensaje}</p>
    </aside>
  {/if}
</article>

<!-- Una pregunta con su respuesta: aviso de acceso restringido, texto con citas, fuentes y valoración. -->
<script lang="ts" module>
  import type { Aviso, RespuestaFinal } from '../lib/api';

  export type Consulta = {
    id: number;
    pregunta: string;
    estado: 'buscando' | 'escribiendo' | 'lista' | 'error';
    texto: string;
    aviso: Aviso | null;
    final: RespuestaFinal | null;
    error: string;
  };
</script>

<script lang="ts">
  import { aHtml } from '../lib/markdown';
  import { sesion } from '../lib/sesion.svelte';
  import Estrellas from './Estrellas.svelte';
  import Fuente from './Fuente.svelte';

  let { consulta }: { consulta: Consulta } = $props();

  let resaltada = $state('');

  const sinEvidencia = $derived(consulta.final?.con_evidencia === false);
  const segundos = $derived(
    consulta.final ? (consulta.final.latencias.total_ms / 1000).toLocaleString(sesion.idioma, { maximumFractionDigits: 1 }) : '',
  );

  function irAFuente(evento: MouseEvent) {
    const marca = (evento.target as HTMLElement).closest<HTMLElement>('[data-cita]')?.dataset.cita;
    if (!marca) return;
    resaltada = marca;
    document.getElementById(`fuente-${consulta.id}-${marca}`)?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }
</script>

<article class="rounded-xl border border-linea bg-superficie shadow-sm">
  <header class="border-b border-linea px-5 py-4 md:px-6">
    <h2 class="font-medium">{consulta.pregunta}</h2>
  </header>

  <div class="space-y-5 px-5 py-5 md:px-6">
    {#if consulta.aviso}
      <aside class="flex gap-3 rounded-lg border border-dashed border-ambar/60 bg-ambar-suave px-4 py-3 text-sm" role="note">
        <svg viewBox="0 0 16 16" class="mt-0.5 size-4 shrink-0 text-ambar" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
          <rect x="3" y="7" width="10" height="7" rx="1.5" />
          <path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2" />
        </svg>
        <p><strong class="font-semibold">{sesion.t.accesoRestringido}:</strong> {consulta.aviso.mensaje}</p>
      </aside>
    {/if}

    {#if consulta.estado === 'buscando'}
      <div class="space-y-2.5" aria-busy="true">
        <p class="text-sm text-pizarra">{sesion.t.buscando}</p>
        <div class="h-3 w-11/12 animate-pulse rounded bg-fondo"></div>
        <div class="h-3 w-9/12 animate-pulse rounded bg-fondo"></div>
      </div>
    {:else if consulta.estado === 'error'}
      <p class="rounded-md bg-error-suave px-3 py-2 text-sm text-error" role="alert">{consulta.error}</p>
    {:else if sinEvidencia}
      <div class="flex gap-3 text-pizarra">
        <span class="mt-0.5 grid size-6 shrink-0 place-items-center rounded-full border border-linea font-mono text-xs" aria-hidden="true">∅</span>
        <div>
          <p class="font-medium text-tinta">{sesion.t.sinEvidencia}</p>
          <p class="mt-1">{consulta.texto}</p>
        </div>
      </div>
    {:else}
      <!-- Las citas son botones dentro del texto: el clic se maneja aquí para no repetir un manejador por cita -->
      <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
      <div class="prosa" aria-live="polite" onclick={irAFuente}>
        {@html aHtml(consulta.texto)}{#if consulta.estado === 'escribiendo'}<span class="ml-0.5 inline-block h-4 w-1.5 animate-pulse bg-acento align-middle"></span>{/if}
      </div>
    {/if}

    {#if consulta.final}
      {#if !sinEvidencia}<p class="font-mono text-xs text-tenue">{consulta.final.etiqueta}</p>{/if}

      {#if consulta.final.fuentes.length > 0}
        <section class="space-y-3">
          <h3 class="text-xs font-semibold tracking-wide text-pizarra uppercase">{sesion.t.fuentes}</h3>
          {#each consulta.final.fuentes as fuente (fuente.marca)}
            <Fuente {fuente} id={`fuente-${consulta.id}-${fuente.marca}`} resaltada={resaltada === fuente.marca} />
          {/each}
        </section>
      {/if}
    {/if}
  </div>

  {#if consulta.final}
    <footer class="flex flex-wrap items-center justify-between gap-3 border-t border-linea px-5 py-3 md:px-6">
      <Estrellas respuestaId={consulta.final.respuesta_id} />
      <span class="font-mono text-xs text-tenue">{segundos} s · {consulta.final.modelo}</span>
    </footer>
  {/if}
</article>

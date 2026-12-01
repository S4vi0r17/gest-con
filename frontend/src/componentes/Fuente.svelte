<!-- Una fuente citada: de qué repositorio, archivo y sección sale, quién la escribió y cuándo cambió. -->
<script lang="ts">
  import { api, ErrorApi, type Fuente } from '../lib/api';
  import { sesion } from '../lib/sesion.svelte';

  let { fuente, id, resaltada }: { fuente: Fuente; id: string; resaltada: boolean } = $props();

  let abierta = $state(false);
  let reporte = $state<'cerrado' | 'escribiendo' | 'enviando' | 'enviado'>('cerrado');
  let motivo = $state('');
  let error = $state('');

  // La sección viene con el título del documento delante; ese ya se muestra arriba
  const seccion = $derived(fuente.seccion.split(' > ').slice(1).join(' › '));

  async function reportar(evento: SubmitEvent) {
    evento.preventDefault();
    reporte = 'enviando';
    error = '';
    try {
      await api.reportar(fuente.documento_id, motivo.trim());
      reporte = 'enviado';
    } catch (excepcion) {
      error = excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
      reporte = 'escribiendo';
    }
  }
</script>

<article
  {id}
  class="scroll-mt-24 rounded-lg border bg-superficie p-4 transition-shadow {resaltada ? 'border-acento shadow-[0_0_0_3px_var(--color-acento-suave)]' : 'border-linea'}"
>
  <div class="flex gap-3">
    <span class="h-fit rounded bg-acento-suave px-1.5 py-0.5 font-mono text-xs font-medium text-acento-oscuro">{fuente.marca}</span>
    <div class="min-w-0 flex-1 space-y-1">
      <p class="font-medium">{fuente.titulo}</p>
      <p class="font-mono text-xs break-words text-pizarra">
        {fuente.proyecto} / {fuente.documento}{#if seccion}<span class="text-acento-oscuro">&nbsp;§ {seccion}</span>{/if}
      </p>
      <p class="font-mono text-xs text-tenue">
        {fuente.autor_original} → {fuente.ultimo_editor} · {sesion.t.modificado}
        <time datetime={fuente.fecha_modificacion}>{fuente.fecha_modificacion}</time>
      </p>
      {#if fuente.antiguo}
        <p class="w-fit rounded-full border border-ambar/40 bg-ambar-suave px-2 py-0.5 text-xs text-ambar">{sesion.t.antiguo}</p>
      {/if}
    </div>
  </div>

  <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 pl-10 text-sm">
    <a href={fuente.enlace} target="_blank" rel="noreferrer" class="text-acento hover:underline">{sesion.t.abrirEnGitlab} ↗</a>
    <button type="button" class="text-acento hover:underline" aria-expanded={abierta} onclick={() => (abierta = !abierta)}>
      {abierta ? sesion.t.ocultarFragmento : sesion.t.verFragmento}
    </button>
    {#if reporte === 'cerrado'}
      <button type="button" class="text-pizarra hover:text-tinta hover:underline" onclick={() => (reporte = 'escribiendo')}>
        {sesion.t.reportar}
      </button>
    {/if}
  </div>

  {#if abierta}
    <pre class="mt-3 ml-10 max-h-72 overflow-auto rounded-md bg-fondo p-3 font-mono text-xs leading-relaxed whitespace-pre-wrap text-pizarra">{fuente.texto}</pre>
  {/if}

  {#if reporte === 'escribiendo' || reporte === 'enviando'}
    <form class="mt-3 ml-10 flex flex-col gap-2 sm:flex-row" onsubmit={reportar}>
      <input
        bind:value={motivo}
        maxlength="500"
        placeholder={sesion.t.motivoReporte}
        aria-label={sesion.t.motivoReporte}
        class="min-w-0 flex-1 rounded-md border border-linea px-3 py-1.5 text-sm"
      />
      <div class="flex gap-2">
        <button type="submit" disabled={reporte === 'enviando'} class="rounded-md bg-tinta px-3 py-1.5 text-sm text-white disabled:opacity-60">
          {sesion.t.enviarReporte}
        </button>
        <button type="button" class="rounded-md px-3 py-1.5 text-sm text-pizarra hover:bg-fondo" onclick={() => (reporte = 'cerrado')}>
          {sesion.t.cancelar}
        </button>
      </div>
    </form>
  {:else if reporte === 'enviado'}
    <p class="mt-3 ml-10 text-sm text-pizarra" role="status">{sesion.t.reportado}</p>
  {/if}
  {#if error}<p class="mt-2 ml-10 text-sm text-error" role="alert">{error}</p>{/if}
</article>

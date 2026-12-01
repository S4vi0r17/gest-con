<!-- La fuente elegida: de qué repositorio, archivo y sección sale, quién la escribió y cuándo cambió. -->
<script lang="ts" module>
  /** La sección viene con el título del documento delante («Guía > Pasos»); ese ya se muestra aparte. */
  export function seccionSinTitulo(seccion: string): string {
    return seccion.split(' > ').slice(1).join(' › ');
  }
</script>

<script lang="ts">
  import { Button } from '$lib/components/ui/button';
  import { api, ErrorApi, type Fuente } from '../lib/api';
  import { sesion } from '../lib/sesion.svelte';

  let { fuente }: { fuente: Fuente } = $props();

  let abierta = $state(false);
  let reporte = $state<'cerrado' | 'escribiendo' | 'enviando' | 'enviado'>('cerrado');
  let motivo = $state('');
  let error = $state('');

  const seccion = $derived(seccionSinTitulo(fuente.seccion));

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

<!-- El latido marca la fuente recién elegida; se repite al cambiar de fuente porque el bloque se vuelve a crear -->
<article class="space-y-2 rounded-md bg-muted p-4 ring-2 ring-resalte motion-safe:animate-[latido_600ms_var(--ease-resorte)]">
  <div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
    <h3 class="font-sans text-base font-semibold tracking-normal">{fuente.titulo}</h3>
    {#if fuente.antiguo}
      <span class="rounded-full bg-warning px-2.5 py-0.5 text-xs font-medium text-warning-foreground">{sesion.t.antiguo}</span>
    {/if}
  </div>
  <p class="font-mono text-sm break-words text-muted-foreground">
    {fuente.proyecto} / {fuente.documento}{#if seccion}<span class="text-accent-foreground">&nbsp;§ {seccion}</span>{/if}
  </p>
  <p class="text-sm text-muted-foreground">
    {fuente.autor_original} → {fuente.ultimo_editor} · {sesion.t.modificado}
    <time class="font-mono" datetime={fuente.fecha_modificacion}>{fuente.fecha_modificacion}</time>
  </p>

  <div class="flex flex-wrap gap-1 pt-1">
    <Button variant="ghost" size="sm" href={fuente.enlace} target="_blank" rel="noreferrer">{sesion.t.abrirEnGitlab} ↗</Button>
    <Button variant="ghost" size="sm" aria-expanded={abierta} onclick={() => (abierta = !abierta)}>
      {abierta ? sesion.t.ocultarFragmento : sesion.t.verFragmento}
    </Button>
    {#if reporte === 'cerrado'}
      <Button variant="ghost" size="sm" class="text-muted-foreground" onclick={() => (reporte = 'escribiendo')}>{sesion.t.reportar}</Button>
    {/if}
  </div>

  {#if abierta}
    <pre class="entra-resorte max-h-72 overflow-auto rounded-sm bg-card p-3 font-mono text-xs leading-relaxed whitespace-pre-wrap text-muted-foreground">{fuente.texto}</pre>
  {/if}

  {#if reporte === 'escribiendo' || reporte === 'enviando'}
    <form class="entra-resorte flex flex-col gap-2 sm:flex-row" onsubmit={reportar}>
      <input
        bind:value={motivo}
        maxlength="500"
        placeholder={sesion.t.motivoReporte}
        aria-label={sesion.t.motivoReporte}
        class="min-h-10 min-w-0 flex-1 rounded-sm bg-card px-3 text-sm ring-[1.5px] ring-input outline-none focus:ring-ring"
      />
      <div class="flex gap-1">
        <Button type="submit" size="sm" disabled={reporte === 'enviando'}>{sesion.t.enviarReporte}</Button>
        <Button variant="ghost" size="sm" onclick={() => (reporte = 'cerrado')}>{sesion.t.cancelar}</Button>
      </div>
    </form>
  {:else if reporte === 'enviado'}
    <p class="entra-resorte text-sm text-muted-foreground" role="status">{sesion.t.reportado}</p>
  {/if}
  {#if error}<p class="entra-resorte text-sm text-destructive" role="alert">{error}</p>{/if}
</article>

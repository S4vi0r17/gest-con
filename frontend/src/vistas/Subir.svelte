<!-- Subir un markdown al repositorio de un proyecto y ver cómo quedó indexado (RF1). -->
<script lang="ts">
  import { Button } from '$lib/components/ui/button';
  import { Label } from '$lib/components/ui/label';
  import * as Select from '$lib/components/ui/select';
  import { api, ErrorApi, type Proyecto, type Subida } from '../lib/api';
  import { ir } from '../lib/ruta.svelte';
  import { sesion } from '../lib/sesion.svelte';

  const TAMANO_MAXIMO = 512 * 1024;

  let proyectos = $state<Proyecto[]>([]);
  let proyecto = $state('');
  let archivo = $state<File | null>(null);
  let arrastrando = $state(false);
  let subiendo = $state(false);
  let resultado = $state<Subida | null>(null);
  let error = $state('');

  $effect(() => {
    api
      .proyectos()
      .then((lista) => {
        proyectos = lista.filter((p) => p.ruta !== 'glosario');
        proyecto ||= proyectos.find((p) => p.ruta === 'big-data')?.ruta ?? proyectos[0]?.ruta ?? '';
      })
      .catch((excepcion) => (error = excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed));
  });

  function elegir(lista: FileList | null | undefined) {
    const elegido = lista?.[0];
    if (!elegido) return;
    resultado = null;
    error = '';
    if (!elegido.name.toLowerCase().endsWith('.md')) error = sesion.t.soloMarkdown;
    else if (elegido.size > TAMANO_MAXIMO) error = sesion.t.archivoGrande;
    else archivo = elegido;
  }

  async function subir(evento: SubmitEvent) {
    evento.preventDefault();
    if (!archivo || !proyecto) return;
    subiendo = true;
    error = '';
    try {
      resultado = await api.subir(proyecto, archivo);
      archivo = null;
    } catch (excepcion) {
      error = excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
    } finally {
      subiendo = false;
    }
  }
</script>

<div class="mx-auto max-w-xl px-4 pt-6 pb-16 md:px-8">
  <h1 class="entra-resorte text-4xl leading-none font-extrabold md:text-5xl">{sesion.t.subirTitulo}</h1>
  <p class="entra-resorte mt-4 text-lg text-muted-foreground" style:--i="1">{sesion.t.subirExplicacion}</p>

  <form class="entra-resorte mt-8 space-y-6 rounded-xl bg-card p-6 md:p-8" style:--i="2" onsubmit={subir}>
    <div class="space-y-2">
      <Label for="proyecto" class="text-base font-semibold">{sesion.t.proyecto}</Label>
      <Select.Root type="single" bind:value={proyecto}>
        <Select.Trigger id="proyecto" class="w-full">{proyectos.find((p) => p.ruta === proyecto)?.nombre ?? ''}</Select.Trigger>
        <Select.Content>
          {#each proyectos as opcion (opcion.ruta)}
            <Select.Item value={opcion.ruta} label={opcion.nombre} />
          {/each}
        </Select.Content>
      </Select.Root>
    </div>

    <div class="space-y-2">
      <span class="text-base font-semibold">{sesion.t.archivo}</span>
      <label
        class="flex cursor-pointer flex-col items-center gap-1 rounded-lg border-2 border-dashed px-4 py-10 text-center [transition:scale_500ms_var(--ease-resorte),border-color_200ms,background-color_200ms] {arrastrando ? 'scale-[1.02] border-resalte bg-accent' : 'border-input hover:border-resalte'}"
        ondragover={(evento) => {
          evento.preventDefault();
          arrastrando = true;
        }}
        ondragleave={() => (arrastrando = false)}
        ondrop={(evento) => {
          evento.preventDefault();
          arrastrando = false;
          elegir(evento.dataTransfer?.files);
        }}
      >
        <input type="file" accept=".md,text/markdown" class="sr-only" onchange={(evento) => elegir(evento.currentTarget.files)} />
        {#if archivo}
          <span class="entra-resorte font-semibold">{archivo.name}</span>
          <span class="font-mono text-sm text-muted-foreground">{(archivo.size / 1024).toLocaleString(sesion.idioma, { maximumFractionDigits: 1 })} KB</span>
        {:else}
          <span>{sesion.t.elegirArchivo}</span>
          <span class="text-sm text-muted-foreground">{sesion.t.limiteArchivo}</span>
        {/if}
      </label>
    </div>

    {#if error}
      <p class="entra-resorte rounded-sm bg-destructive/12 px-4 py-3" role="alert"><b class="text-destructive">{sesion.t.etiquetaError}:</b> {error}</p>
    {/if}

    <Button type="submit" class="w-full" disabled={!archivo || !proyecto || subiendo}>{subiendo ? sesion.t.subiendo : sesion.t.subir}</Button>
  </form>

  {#if resultado}
    <section class="entra-resorte mt-6 space-y-1 rounded-lg bg-muted p-5" role="status">
      <p class="font-semibold text-accent-foreground">{resultado.nuevo ? sesion.t.subido : sesion.t.reemplazado}</p>
      <p class="font-mono text-sm select-text">{resultado.proyecto} / {resultado.ruta}</p>
      <p class="text-sm text-muted-foreground">
        <span class="font-mono">{resultado.fragmentos}</span>
        {sesion.t.fragmentos} · <span class="font-mono">{resultado.hallazgos}</span>
        {sesion.t.secretosOcultos}
      </p>
      <Button variant="ghost" size="sm" class="-ml-3.5" onclick={() => ir('/preguntar')}>{sesion.t.preguntarSobreEl} →</Button>
    </section>
  {/if}
</div>

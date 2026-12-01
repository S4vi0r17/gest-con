<!-- Subir un markdown al repositorio de un proyecto y ver cómo quedó indexado (RF1). -->
<script lang="ts">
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
        proyecto ||= proyectos[0]?.ruta ?? '';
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

<div class="mx-auto max-w-2xl px-4 py-8 md:px-6">
  <h1 class="text-2xl font-semibold">{sesion.t.subirTitulo}</h1>
  <p class="mt-2 text-pizarra">{sesion.t.subirExplicacion}</p>

  <form class="mt-8 space-y-6 rounded-xl border border-linea bg-superficie p-6 shadow-sm" onsubmit={subir}>
    <label class="block">
      <span class="text-sm font-medium">{sesion.t.proyecto}</span>
      <select bind:value={proyecto} class="mt-1.5 block w-full rounded-md border border-linea bg-superficie px-3 py-2">
        {#each proyectos as opcion (opcion.ruta)}
          <option value={opcion.ruta}>{opcion.nombre}</option>
        {/each}
      </select>
    </label>

    <div>
      <span class="text-sm font-medium">{sesion.t.archivo}</span>
      <label
        class="mt-1.5 flex cursor-pointer flex-col items-center gap-1 rounded-lg border-2 border-dashed px-4 py-8 text-center transition-colors {arrastrando ? 'border-acento bg-acento-suave' : 'border-linea hover:border-acento'}"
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
          <span class="font-mono text-sm">{archivo.name}</span>
          <span class="text-xs text-tenue">{(archivo.size / 1024).toLocaleString(sesion.idioma, { maximumFractionDigits: 1 })} KB</span>
        {:else}
          <span class="text-sm">{sesion.t.elegirArchivo}</span>
          <span class="text-xs text-tenue">{sesion.t.limiteArchivo}</span>
        {/if}
      </label>
    </div>

    {#if error}
      <p class="rounded-md bg-error-suave px-3 py-2 text-sm text-error" role="alert">{error}</p>
    {/if}

    <button
      type="submit"
      disabled={!archivo || !proyecto || subiendo}
      class="w-full rounded-lg bg-acento px-4 py-2.5 font-medium text-white transition-colors hover:bg-acento-oscuro disabled:opacity-50"
    >
      {subiendo ? sesion.t.subiendo : sesion.t.subir}
    </button>
  </form>

  {#if resultado}
    <section class="mt-6 rounded-xl border border-acento/40 bg-acento-suave p-5" role="status">
      <p class="font-medium text-acento-oscuro">{resultado.nuevo ? sesion.t.subido : sesion.t.reemplazado}</p>
      <p class="mt-1 font-mono text-sm text-tinta">{resultado.proyecto} / {resultado.ruta}</p>
      <p class="mt-1 font-mono text-xs text-pizarra">
        {resultado.fragmentos} {sesion.t.fragmentos} · {resultado.hallazgos} {sesion.t.secretosOcultos}
      </p>
      <button type="button" class="mt-3 text-sm text-acento-oscuro hover:underline" onclick={() => ir('preguntar')}>
        {sesion.t.preguntarSobreEl} →
      </button>
    </section>
  {/if}
</div>

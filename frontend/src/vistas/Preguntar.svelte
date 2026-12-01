<script lang="ts">
  import Filtros from '../componentes/Filtros.svelte';
  import Respuesta, { type Consulta } from '../componentes/Respuesta.svelte';
  import { api, ErrorApi, type Filtros as TipoFiltros, type Proyecto } from '../lib/api';
  import { sesion } from '../lib/sesion.svelte';

  let proyectos = $state<Proyecto[]>([]);
  let filtros = $state<TipoFiltros>({ proyectos: [], tipos: [], idiomas: [] });
  let pregunta = $state('');
  let consultas = $state<Consulta[]>([]);
  let enCurso = $state(false);
  let siguienteId = 1;

  $effect(() => {
    api.proyectos().then((lista) => (proyectos = lista)).catch(() => (proyectos = []));
  });

  async function preguntar(texto: string) {
    const limpia = texto.trim();
    if (limpia.length < 3 || enCurso) return;

    consultas.unshift({ id: siguienteId++, pregunta: limpia, estado: 'buscando', texto: '', aviso: null, final: null, error: '' });
    const consulta = consultas[0];
    pregunta = '';
    enCurso = true;
    try {
      await api.preguntar(limpia, $state.snapshot(filtros), ({ evento, datos }) => {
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
      });
    } catch (excepcion) {
      consulta.estado = 'error';
      consulta.error = excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
    } finally {
      enCurso = false;
    }
  }

  function alEscribir(evento: KeyboardEvent) {
    if (evento.key === 'Enter' && !evento.shiftKey) {
      evento.preventDefault();
      preguntar(pregunta);
    }
  }
</script>

<div class="mx-auto grid max-w-6xl gap-6 px-4 py-6 md:grid-cols-[15rem_minmax(0,1fr)] md:gap-10 md:px-6 md:py-8">
  <aside>
    <details class="rounded-lg border border-linea bg-superficie p-4 md:hidden">
      <summary class="cursor-pointer text-sm font-medium">{sesion.t.filtros}</summary>
      <div class="mt-4"><Filtros {proyectos} bind:filtros /></div>
    </details>
    <div class="sticky top-6 hidden md:block"><Filtros {proyectos} bind:filtros /></div>
  </aside>

  <section class="min-w-0 space-y-6">
    <form
      class="rounded-xl border border-linea bg-superficie p-2 shadow-sm focus-within:border-acento"
      onsubmit={(evento) => {
        evento.preventDefault();
        preguntar(pregunta);
      }}
    >
      <textarea
        bind:value={pregunta}
        onkeydown={alEscribir}
        rows="2"
        maxlength="1000"
        placeholder={sesion.t.placeholderPregunta}
        aria-label={sesion.t.placeholderPregunta}
        class="block w-full resize-none bg-transparent px-3 py-2 text-base outline-none placeholder:text-tenue"
      ></textarea>
      <div class="flex items-center justify-between gap-3 px-3 pb-1">
        <span class="hidden font-mono text-xs text-tenue sm:block">{sesion.t.ayudaEnviar}</span>
        <button
          type="submit"
          disabled={enCurso || pregunta.trim().length < 3}
          class="ml-auto rounded-lg bg-acento px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-acento-oscuro disabled:opacity-50"
        >
          {sesion.t.preguntar}
        </button>
      </div>
    </form>

    {#if consultas.length === 0}
      <div class="rounded-xl border border-dashed border-linea px-5 py-6">
        <p class="text-sm text-pizarra">{sesion.t.pruebaCon}</p>
        <ul class="mt-3 flex flex-col gap-2">
          {#each sesion.t.ejemplos as ejemplo (ejemplo)}
            <li>
              <button type="button" class="text-left text-acento hover:underline" onclick={() => preguntar(ejemplo)}>{ejemplo}</button>
            </li>
          {/each}
        </ul>
      </div>
    {/if}

    {#each consultas as consulta (consulta.id)}
      <Respuesta {consulta} />
    {/each}
  </section>
</div>

<script lang="ts">
  import Flecha from '@lucide/svelte/icons/chevron-down';

  import { Button } from '$lib/components/ui/button';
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

<div class="mx-auto grid max-w-7xl gap-8 px-4 pt-2 pb-16 md:grid-cols-[15rem_minmax(0,1fr)] md:gap-12 md:px-8">
  <aside>
    <details class="group rounded-lg bg-card p-4 md:hidden">
      <summary class="flex min-h-8 list-none items-center justify-between font-semibold [&::-webkit-details-marker]:hidden">
        {sesion.t.filtros}
        <Flecha class="size-5 text-muted-foreground transition-transform duration-500 ease-(--ease-resorte) group-open:rotate-180" />
      </summary>
      <div class="mt-4"><Filtros {proyectos} bind:filtros prefijo="movil" /></div>
    </details>
    <div class="sticky top-6 hidden md:block"><Filtros {proyectos} bind:filtros prefijo="web" /></div>
  </aside>

  <section class="min-w-0 space-y-10">
    <form
      class="flex items-end gap-3 rounded-[1.75rem] bg-card p-2 pl-6 ring-[1.5px] ring-input transition-shadow focus-within:ring-2 focus-within:ring-ring"
      onsubmit={(evento) => {
        evento.preventDefault();
        preguntar(pregunta);
      }}
    >
      <textarea
        bind:value={pregunta}
        onkeydown={alEscribir}
        rows="1"
        maxlength="1000"
        placeholder={sesion.t.placeholderPregunta}
        aria-label={sesion.t.placeholderPregunta}
        class="field-sizing-content block max-h-48 min-h-12 flex-1 resize-none bg-transparent py-3 text-[1.05rem] outline-none placeholder:text-muted-foreground"
      ></textarea>
      <Button type="submit" class="rounded-full" disabled={enCurso || pregunta.trim().length < 3}>{sesion.t.preguntar}</Button>
    </form>

    {#if consultas.length === 0}
      <div class="entra-resorte space-y-4">
        <p class="text-muted-foreground">{sesion.t.pruebaCon}</p>
        <ul class="flex flex-wrap gap-2">
          {#each sesion.t.ejemplos as ejemplo, i (ejemplo)}
            <li class="entra-resorte" style:--i={i}>
              <button type="button" class="presionable min-h-11 rounded-full bg-muted px-5 text-left hover:bg-accent hover:text-accent-foreground" onclick={() => preguntar(ejemplo)}>
                {ejemplo}
              </button>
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

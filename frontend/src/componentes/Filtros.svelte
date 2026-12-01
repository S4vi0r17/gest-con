<!-- Filtros de la búsqueda. Una lista vacía significa «todos». -->
<script lang="ts">
  import type { Filtros, Proyecto } from '../lib/api';
  import { sesion } from '../lib/sesion.svelte';

  let { proyectos, filtros = $bindable() }: { proyectos: Proyecto[]; filtros: Filtros } = $props();

  const tipos = ['guia', 'referencia', 'estado-proyecto', 'glosario'];
  const idiomas = [
    { valor: 'es', nombre: 'Español' },
    { valor: 'en', nombre: 'English' },
  ];

  function alternar(lista: string[], valor: string): string[] {
    return lista.includes(valor) ? lista.filter((v) => v !== valor) : [...lista, valor];
  }
</script>

{#snippet casilla(marcada: boolean, texto: string, alCambiar: () => void, detalle = '')}
  <label class="flex cursor-pointer items-center gap-2.5 py-1 text-sm">
    <input type="checkbox" class="size-4 accent-acento" checked={marcada} onchange={alCambiar} />
    <span class="flex-1">{texto}</span>
    {#if detalle}<span class="font-mono text-xs text-tenue">{detalle}</span>{/if}
  </label>
{/snippet}

<div class="space-y-6">
  <fieldset>
    <legend class="mb-2 text-xs font-semibold tracking-wide text-pizarra uppercase">{sesion.t.proyectos}</legend>
    {@render casilla(filtros.proyectos.length === 0, sesion.t.todosMisProyectos, () => (filtros.proyectos = []))}
    {#each proyectos as proyecto (proyecto.ruta)}
      {@render casilla(
        filtros.proyectos.includes(proyecto.ruta),
        proyecto.nombre,
        () => (filtros.proyectos = alternar(filtros.proyectos, proyecto.ruta)),
        String(proyecto.documentos),
      )}
    {/each}
  </fieldset>

  <fieldset>
    <legend class="mb-2 text-xs font-semibold tracking-wide text-pizarra uppercase">{sesion.t.tipoDocumento}</legend>
    {#each tipos as tipo (tipo)}
      {@render casilla(filtros.tipos.length === 0 || filtros.tipos.includes(tipo), sesion.t.tipos[tipo], () => {
        const actuales = filtros.tipos.length === 0 ? tipos : filtros.tipos;
        const nuevos = alternar(actuales, tipo);
        filtros.tipos = nuevos.length === tipos.length ? [] : nuevos;
      })}
    {/each}
  </fieldset>

  <fieldset>
    <legend class="mb-2 text-xs font-semibold tracking-wide text-pizarra uppercase">{sesion.t.idiomaDocumento}</legend>
    {#each idiomas as idioma (idioma.valor)}
      {@render casilla(filtros.idiomas.length === 0 || filtros.idiomas.includes(idioma.valor), idioma.nombre, () => {
        const actuales = filtros.idiomas.length === 0 ? idiomas.map((i) => i.valor) : filtros.idiomas;
        const nuevos = alternar(actuales, idioma.valor);
        filtros.idiomas = nuevos.length === idiomas.length ? [] : nuevos;
      })}
    {/each}
  </fieldset>
</div>

<!-- Filtros de la búsqueda. Una lista vacía significa «todos». -->
<script lang="ts">
  import { Checkbox } from '$lib/components/ui/checkbox';
  import { Label } from '$lib/components/ui/label';
  import type { Filtros, Proyecto } from '../lib/api';
  import { sesion } from '../lib/sesion.svelte';

  let { proyectos, filtros = $bindable(), prefijo }: { proyectos: Proyecto[]; filtros: Filtros; prefijo: string } = $props();

  const tipos = ['guia', 'referencia', 'estado-proyecto', 'glosario'];
  const idiomas = [
    { valor: 'es', nombre: 'Español' },
    { valor: 'en', nombre: 'English' },
  ];

  function alternar(lista: string[], valor: string): string[] {
    return lista.includes(valor) ? lista.filter((v) => v !== valor) : [...lista, valor];
  }

  // En tipos e idiomas, todo marcado equivale a no filtrar
  function alternarTodos(actuales: string[], todos: string[], valor: string): string[] {
    const nuevos = alternar(actuales.length === 0 ? todos : actuales, valor);
    return nuevos.length === todos.length ? [] : nuevos;
  }
</script>

{#snippet casilla(id: string, marcada: boolean, texto: string, alCambiar: () => void, detalle = '')}
  <div class="flex min-h-10 items-center gap-3">
    <Checkbox id={`${prefijo}-${id}`} checked={marcada} onCheckedChange={alCambiar} />
    <Label for={`${prefijo}-${id}`} class="flex-1 cursor-pointer text-[0.95rem] font-normal">{texto}</Label>
    {#if detalle}<span class="font-mono text-xs text-muted-foreground">{detalle}</span>{/if}
  </div>
{/snippet}

<div class="space-y-7">
  <fieldset>
    <legend class="mb-2 text-sm font-semibold text-muted-foreground">{sesion.t.proyectos}</legend>
    {@render casilla('todos', filtros.proyectos.length === 0, sesion.t.todosMisProyectos, () => (filtros.proyectos = []))}
    {#each proyectos as proyecto (proyecto.ruta)}
      {@render casilla(
        proyecto.ruta,
        filtros.proyectos.includes(proyecto.ruta),
        proyecto.nombre,
        () => (filtros.proyectos = alternar(filtros.proyectos, proyecto.ruta)),
        String(proyecto.documentos),
      )}
    {/each}
  </fieldset>

  <fieldset>
    <legend class="mb-2 text-sm font-semibold text-muted-foreground">{sesion.t.tipoDocumento}</legend>
    {#each tipos as tipo (tipo)}
      {@render casilla(tipo, filtros.tipos.length === 0 || filtros.tipos.includes(tipo), sesion.t.tipos[tipo], () => (filtros.tipos = alternarTodos(filtros.tipos, tipos, tipo)))}
    {/each}
  </fieldset>

  <fieldset>
    <legend class="mb-2 text-sm font-semibold text-muted-foreground">{sesion.t.idiomaDocumento}</legend>
    {#each idiomas as idioma (idioma.valor)}
      {@render casilla(
        idioma.valor,
        filtros.idiomas.length === 0 || filtros.idiomas.includes(idioma.valor),
        idioma.nombre,
        () => (filtros.idiomas = alternarTodos(filtros.idiomas, ['es', 'en'], idioma.valor)),
      )}
    {/each}
  </fieldset>
</div>

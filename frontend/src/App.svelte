<script lang="ts">
  import { ModeWatcher } from 'mode-watcher';

  import Cabecera from './componentes/Cabecera.svelte';
  import { ruta } from './lib/ruta.svelte';
  import { sesion } from './lib/sesion.svelte';
  import Borrador from './vistas/Borrador.svelte';
  import Login from './vistas/Login.svelte';
  import Panel from './vistas/Panel.svelte';
  import Preguntar from './vistas/Preguntar.svelte';
  import Proyectos from './vistas/Proyectos.svelte';
  import Subir from './vistas/Subir.svelte';
</script>

<!-- Cambio de clase en el acto: lo necesita la transición de tema -->
<ModeWatcher synchronousModeChanges />

{#if sesion.perfil}
  <Cabecera />
  <main>
    {#if ruta.vista === 'subir'}
      <Subir />
    {:else if ruta.vista === 'proyectos'}
      <Proyectos />
    {:else if ruta.vista === 'panel'}
      <Panel />
    {:else if ruta.vista === 'borrador' && ruta.id}
      {#key ruta.id}<Borrador id={ruta.id} />{/key}
    {:else}
      <Preguntar />
    {/if}
  </main>
{:else}
  <Login />
{/if}

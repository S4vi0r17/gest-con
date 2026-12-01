<script lang="ts">
  import { ModeWatcher } from 'mode-watcher';

  import Cabecera from './componentes/Cabecera.svelte';
  import { ruta } from './lib/ruta.svelte';
  import { sesion } from './lib/sesion.svelte';
  import Login from './vistas/Login.svelte';
  import Preguntar from './vistas/Preguntar.svelte';
  import Subir from './vistas/Subir.svelte';
</script>

<!-- Cambio de clase en el acto: lo necesita la transición de tema -->
<ModeWatcher synchronousModeChanges />

{#if sesion.perfil}
  <Cabecera />
  <main>
    {#if ruta.vista === 'subir'}
      <Subir />
    {:else}
      <Preguntar />
    {/if}
  </main>
{:else}
  <Login />
{/if}

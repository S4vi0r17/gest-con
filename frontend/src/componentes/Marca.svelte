<!-- El § alude a lo que distingue al asistente: cita la sección de cada fuente. -->
<script lang="ts">
  import { sesion } from '../lib/sesion.svelte';

</script>

<div class="flex items-center gap-2.5">
  <span class="forma-firma grid size-9 place-items-center bg-primary font-display text-lg font-bold text-primary-foreground" aria-hidden="true">§</span>
  <span class="hidden font-display text-lg leading-tight font-bold sm:inline">{sesion.t.titulo}</span>
</div>

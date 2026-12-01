<!-- Nombre del producto. El § alude a lo que distingue al asistente: cita la sección de cada fuente. -->
<script lang="ts">
  import { sesion } from '../lib/sesion.svelte';
</script>

<div class="flex items-center gap-2.5">
  <span class="grid size-8 place-items-center rounded-md bg-acento font-mono text-lg leading-none text-white" aria-hidden="true">§</span>
  <p class="leading-tight">
    <span class="block font-semibold">{sesion.t.titulo}</span>
    <span class="block font-mono text-xs text-pizarra">{sesion.t.area}</span>
  </p>
</div>

<script lang="ts">
  import Luna from '@lucide/svelte/icons/moon';
  import Sol from '@lucide/svelte/icons/sun';
  import { toggleMode } from 'mode-watcher';

  import { Button } from '$lib/components/ui/button';
  import { sesion } from '../lib/sesion.svelte';
</script>

<Button variant="ghost" size="icon" onclick={toggleMode} aria-label={sesion.t.cambiarTema} title={sesion.t.cambiarTema}>
  <Sol class="size-5 dark:hidden" />
  <Luna class="hidden size-5 dark:block" />
</Button>

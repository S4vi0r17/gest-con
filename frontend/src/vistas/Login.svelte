<script lang="ts">
  import { Button } from '$lib/components/ui/button';
  import BotonTema from '../componentes/BotonTema.svelte';
  import Marca from '../componentes/Marca.svelte';
  import SelectorIdioma from '../componentes/SelectorIdioma.svelte';
  import { api, ErrorApi, type UsuarioDePrueba } from '../lib/api';
  import { sesion } from '../lib/sesion.svelte';
  import { conTransicion } from '../lib/transicion';

  let usuarios = $state<UsuarioDePrueba[] | null>(null);
  let cargando = $state(false);
  let error = $state('');

  async function mostrarUsuarios() {
    cargando = true;
    error = '';
    try {
      usuarios = await api.usuarios();
    } catch (excepcion) {
      error = excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
    } finally {
      cargando = false;
    }
  }

  async function entrar(usuario: string) {
    error = '';
    try {
      const { token, usuario: perfil } = await api.entrar(usuario);
      await conTransicion(() => sesion.entrar(token, perfil));
    } catch (excepcion) {
      error = excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
    }
  }
</script>

<div class="flex min-h-screen flex-col">
  <header class="mx-auto flex w-full max-w-7xl items-center justify-end gap-2 px-4 py-4 md:px-8">
    <SelectorIdioma /><BotonTema />
  </header>

  <main class="flex flex-1 items-start justify-center px-4 pt-10 pb-16 md:pt-20">
    <section class="entra-resorte w-full max-w-md space-y-6">
      <Marca grande />
      <h1 class="text-5xl leading-none font-extrabold md:text-6xl">{sesion.t.bienvenida}</h1>
      <p class="text-lg text-muted-foreground">{sesion.t.explicacionLogin}</p>

      {#if usuarios}
        <div class="space-y-3">
          <h2 class="font-sans text-sm font-semibold tracking-normal text-muted-foreground">{sesion.t.elegirUsuario}</h2>
          <ul class="overflow-hidden rounded-lg bg-card">
            {#each usuarios as usuario, i (usuario.usuario)}
              <li class="entra-resorte border-t first:border-t-0" style:--i={i}>
                <button
                  type="button"
                  class="flex min-h-16 w-full items-center gap-3 px-5 py-3 text-left transition-colors hover:bg-accent focus-visible:bg-accent"
                  onclick={() => entrar(usuario.usuario)}
                >
                  <span class="min-w-0 flex-1">
                    <span class="block font-semibold">{usuario.nombre}</span>
                    <span class="block text-sm text-muted-foreground">{sesion.t.roles[usuario.rol] ?? usuario.rol}</span>
                  </span>
                  <span class="rounded-md px-1.5 font-mono text-xs font-semibold text-muted-foreground uppercase ring-1 ring-input">{usuario.idioma}</span>
                </button>
              </li>
            {/each}
          </ul>
          <p class="text-sm text-muted-foreground">{sesion.t.notaSimulacion}</p>
        </div>
      {:else}
        <Button class="w-full" disabled={cargando} onclick={mostrarUsuarios}>{sesion.t.entrarConGitlab}</Button>
      {/if}

      {#if error}
        <p class="entra-resorte rounded-sm bg-destructive/12 px-4 py-3 text-sm" role="alert"><b class="text-destructive">{sesion.t.etiquetaError}:</b> {error}</p>
      {/if}
    </section>
  </main>
</div>

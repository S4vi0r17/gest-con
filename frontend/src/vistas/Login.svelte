<script lang="ts">
  import Marca from '../componentes/Marca.svelte';
  import SelectorIdioma from '../componentes/SelectorIdioma.svelte';
  import { api, ErrorApi, type UsuarioDePrueba } from '../lib/api';
  import { sesion } from '../lib/sesion.svelte';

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
      sesion.entrar(token, perfil);
    } catch (excepcion) {
      error = excepcion instanceof ErrorApi ? excepcion.message : sesion.t.errorRed;
    }
  }
</script>

<div class="flex min-h-screen flex-col">
  <header class="border-b border-linea bg-superficie">
    <div class="mx-auto max-w-6xl px-4 py-3 md:px-6"><Marca /></div>
  </header>

  <main class="flex flex-1 items-start justify-center px-4 py-12 md:py-20">
    <section class="w-full max-w-lg rounded-xl border border-linea bg-superficie p-6 shadow-sm md:p-10">
      <h1 class="text-2xl font-semibold">{sesion.t.bienvenida}</h1>
      <p class="mt-2 text-pizarra">{sesion.t.explicacionLogin}</p>

      {#if usuarios}
        <h2 class="mt-8 text-sm font-medium text-pizarra">{sesion.t.elegirUsuario}</h2>
        <ul class="mt-3 divide-y divide-linea overflow-hidden rounded-lg border border-linea">
          {#each usuarios as usuario (usuario.usuario)}
            <li>
              <button
                type="button"
                class="flex w-full items-center gap-3 px-4 py-3 text-left transition-colors hover:bg-acento-suave focus-visible:bg-acento-suave"
                onclick={() => entrar(usuario.usuario)}
              >
                <span class="min-w-0 flex-1">
                  <span class="block font-medium">{usuario.nombre}</span>
                  <span class="block text-sm text-pizarra">{sesion.t.roles[usuario.rol] ?? usuario.rol}</span>
                </span>
                <span class="font-mono text-xs text-tenue">{usuario.usuario}</span>
                <span class="rounded border border-linea px-1.5 font-mono text-xs uppercase text-pizarra">{usuario.idioma}</span>
              </button>
            </li>
          {/each}
        </ul>
        <p class="mt-3 text-xs text-tenue">{sesion.t.notaSimulacion}</p>
      {:else}
        <button
          type="button"
          class="mt-8 w-full rounded-lg bg-acento px-4 py-3 font-medium text-white transition-colors hover:bg-acento-oscuro disabled:opacity-60"
          disabled={cargando}
          onclick={mostrarUsuarios}
        >
          {sesion.t.entrarConGitlab}
        </button>
      {/if}

      {#if error}
        <p class="mt-4 rounded-md bg-error-suave px-3 py-2 text-sm text-error" role="alert">{error}</p>
      {/if}

      <div class="mt-8 flex items-center justify-between gap-3 border-t border-linea pt-5 text-sm text-pizarra">
        <span>{sesion.t.idiomaInterfaz}</span>
        <SelectorIdioma />
      </div>
    </section>
  </main>
</div>

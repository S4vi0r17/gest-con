// Sesión del usuario e idioma de la interfaz. Se recuerdan en el navegador; si no se puede, se pierden al recargar.

import { textos, type Idioma } from './textos';

export type Perfil = {
  usuario: string;
  nombre: string;
  rol: string;
  idioma: Idioma;
  proyectos: string[];
};

function leer<T>(clave: string): T | null {
  try {
    const valor = localStorage.getItem(clave);
    return valor ? (JSON.parse(valor) as T) : null;
  } catch {
    return null;
  }
}

function guardar(clave: string, valor: unknown): void {
  try {
    if (valor === null) localStorage.removeItem(clave);
    else localStorage.setItem(clave, JSON.stringify(valor));
  } catch {
    // Navegador sin almacenamiento: la sesión dura hasta recargar
  }
}

/** El idioma también va en el documento: lo leen los lectores de pantalla y el título de la pestaña. */
function aplicarIdioma(idioma: Idioma): void {
  document.documentElement.lang = idioma;
  document.title = `${textos[idioma].titulo} · ${textos[idioma].area}`;
}

class Sesion {
  token = $state<string | null>(leer('token'));
  perfil = $state<Perfil | null>(leer('perfil'));
  idioma = $state<Idioma>(leer('idioma') ?? 'es');

  t = $derived(textos[this.idioma]);

  constructor() {
    aplicarIdioma(this.idioma);
  }

  entrar(token: string, perfil: Perfil): void {
    this.token = token;
    this.perfil = perfil;
    this.cambiarIdioma(perfil.idioma);
    guardar('token', token);
    guardar('perfil', perfil);
  }

  salir(): void {
    this.token = null;
    this.perfil = null;
    guardar('token', null);
    guardar('perfil', null);
  }

  cambiarIdioma(idioma: Idioma): void {
    this.idioma = idioma;
    aplicarIdioma(idioma);
    guardar('idioma', idioma);
  }
}

export const sesion = new Sesion();

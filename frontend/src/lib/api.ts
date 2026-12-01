// Llamadas a la API. Cada error llega como ErrorApi con un mensaje para mostrar.

import { sesion, type Perfil } from './sesion.svelte';

export class ErrorApi extends Error {
  constructor(
    mensaje: string,
    readonly estado: number,
  ) {
    super(mensaje);
  }
}

export type UsuarioDePrueba = { usuario: string; nombre: string; rol: string; idioma: 'es' | 'en' };
export type Proyecto = { ruta: string; nombre: string; documentos: number };

export type Fuente = {
  marca: string;
  documento_id: number;
  proyecto: string;
  documento: string;
  titulo: string;
  seccion: string;
  fecha_modificacion: string;
  autor_original: string;
  ultimo_editor: string;
  antiguo: boolean;
  enlace: string;
  texto: string;
};

export type Aviso = { proyectos: string[]; mensaje: string };

export type RespuestaFinal = {
  respuesta_id: number;
  respuesta: string;
  con_evidencia: boolean;
  etiqueta: string;
  fuentes: Fuente[];
  aviso_restringido: Aviso | null;
  modelo: string;
  latencias: { total_ms: number };
};

export type Filtros = { proyectos: string[]; tipos: string[]; idiomas: string[] };

export type EventoConsulta =
  | { evento: 'meta'; datos: { idioma: string } }
  | { evento: 'aviso'; datos: Aviso }
  | { evento: 'token'; datos: { texto: string } }
  | { evento: 'final'; datos: RespuestaFinal }
  | { evento: 'error'; datos: { detail: string } };

export type Subida = {
  documento_id: number;
  proyecto: string;
  ruta: string;
  nuevo: boolean;
  fragmentos: number;
  hallazgos: number;
};

export type Modo = 'normal' | 'estado-proyecto';

export type PasoDeLectura = {
  paso: number;
  documento_id: number;
  ruta: string;
  titulo: string;
  tipo: string | null;
  fecha_modificacion: string;
  citas: number;
  enlace: string;
  justificacion: string | null;
};

export type RutaDeLectura = { proyecto: string; nombre: string; justificada: boolean; documentos: PasoDeLectura[] };

export type Ejecucion = {
  id: number;
  origen: 'manual' | 'subida' | 'publicacion';
  inicio: string;
  estado: 'en-curso' | 'ok' | 'error';
  error: string | null;
  duracion_ms: number | null;
  documentos_leidos: number;
  documentos_cambiados: number;
  documentos_excluidos: number;
  documentos_borrados: number;
  fragmentos_creados: number;
  hallazgos: number;
};

export type EstadoIndexacion = {
  ejecuciones: Ejecucion[];
  proyectos: { ruta: string; nombre: string; lider: string; vigentes: number; excluidos: number; fragmentos: number }[];
};

export type Hallazgo = {
  id: number;
  tipo: string;
  linea: number | null;
  estado: string;
  notificado_a: string;
  proyecto: string;
  documento: string;
  seccion: string | null;
};

export type Reporte = {
  id: number;
  motivo: string | null;
  estado: string;
  creado_en: string;
  usuario: string | null;
  proyecto: string;
  documento: string;
  titulo: string;
};

export type Indicadores = {
  consultas: number;
  latencia_p95_ms: number | null;
  con_evidencia: number | null;
  valoracion: number | null;
  valoraciones: number;
  citas_validas: number | null;
  errores: number;
};

export type Metricas = { total: Indicadores; por_idioma: (Indicadores & { idioma: string | null })[] };

export type Vacio = {
  id: number;
  pregunta: string;
  idioma: string | null;
  veces: number;
  ultima: string;
  borrador: { id: number; estado: 'borrador' | 'publicado' } | null;
  documento: { proyecto: string; ruta: string; enlace: string } | null;
};

export type Borrador = {
  id: number;
  pregunta: string;
  idioma: string;
  contenido: string;
  estado: 'borrador' | 'publicado';
  proyecto: string;
  proyecto_nombre: string;
  documento: string | null;
  enlace: string | null;
  advertencia: string | null;
  marcadores: number;
};

export type Publicacion = { documento_id: number; proyecto: string; ruta: string; enlace: string; pregunta: string };

async function pedir<T>(ruta: string, opciones: RequestInit = {}): Promise<T> {
  const respuesta = await enviar(ruta, opciones);
  return (await respuesta.json()) as T;
}

async function enviar(ruta: string, opciones: RequestInit): Promise<Response> {
  const cabeceras = new Headers(opciones.headers);
  if (sesion.token) cabeceras.set('authorization', `Bearer ${sesion.token}`);
  if (typeof opciones.body === 'string') cabeceras.set('content-type', 'application/json');

  let respuesta: Response;
  try {
    respuesta = await fetch(ruta, { ...opciones, headers: cabeceras });
  } catch {
    throw new ErrorApi(sesion.t.errorRed, 0);
  }
  if (respuesta.status === 401 && sesion.token) sesion.salir();
  if (!respuesta.ok) throw new ErrorApi(await detalle(respuesta), respuesta.status);
  return respuesta;
}

async function detalle(respuesta: Response): Promise<string> {
  try {
    const cuerpo = (await respuesta.json()) as { detail?: unknown };
    if (typeof cuerpo.detail === 'string') return cuerpo.detail;
    if (Array.isArray(cuerpo.detail)) return 'Revisa los datos enviados.';
  } catch {
    // Sin cuerpo JSON: se usa el estado HTTP
  }
  return `Error ${respuesta.status}`;
}

/** Filtros vacíos no se envían: significa «todos». */
function filtrosActivos(filtros: Filtros): Partial<Filtros> {
  return Object.fromEntries(Object.entries(filtros).filter(([, valores]) => valores.length > 0));
}

export const api = {
  usuarios: () => pedir<UsuarioDePrueba[]>('/api/auth/usuarios'),

  entrar: (usuario: string) =>
    pedir<{ token: string; usuario: Perfil }>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ usuario }),
    }),

  proyectos: () => pedir<Proyecto[]>('/api/proyectos'),

  valorar: (respuestaId: number, puntaje: number) =>
    pedir(`/api/respuestas/${respuestaId}/valoracion`, { method: 'POST', body: JSON.stringify({ puntaje }) }),

  reportar: (documentoId: number, motivo: string) =>
    pedir(`/api/documentos/${documentoId}/reportes`, {
      method: 'POST',
      body: JSON.stringify({ motivo: motivo || null }),
    }),

  rutaDeLectura: (proyecto: string) =>
    pedir<RutaDeLectura>(`/api/proyectos/${encodeURIComponent(proyecto)}/ruta-lectura?idioma=${sesion.idioma}`),

  panel: {
    estado: () => pedir<EstadoIndexacion>('/api/admin/estado'),
    hallazgos: () => pedir<Hallazgo[]>('/api/admin/hallazgos'),
    reportes: () => pedir<Reporte[]>('/api/admin/reportes'),
    metricas: () => pedir<Metricas>('/api/admin/metricas'),
    vacios: () => pedir<Vacio[]>('/api/admin/sin-evidencia'),
    reindexar: () => pedir<Record<string, number>>('/api/admin/reindexar', { method: 'POST' }),
  },

  redactarBorrador: (vacioId: number, proyecto: string) =>
    pedir<Borrador>(`/api/vacios/${vacioId}/borrador`, { method: 'POST', body: JSON.stringify({ proyecto }) }),

  borrador: (id: number) => pedir<Borrador>(`/api/borradores/${id}`),

  /** `alSalir` deja terminar el envío aunque la pestaña se cierre. */
  guardarBorrador: (id: number, contenido: string, alSalir = false) =>
    pedir<Borrador>(`/api/borradores/${id}`, { method: 'PUT', body: JSON.stringify({ contenido }), keepalive: alSalir }),

  publicarBorrador: (id: number) => pedir<Publicacion>(`/api/borradores/${id}/publicar`, { method: 'POST' }),

  subir: (proyecto: string, archivo: File) => {
    const formulario = new FormData();
    formulario.set('proyecto', proyecto);
    formulario.set('archivo', archivo);
    return pedir<Subida>('/api/documentos', { method: 'POST', body: formulario });
  },

  /** Consulta en streaming (Server-Sent Events): llama a alEvento con cada evento a medida que llega. */
  async preguntar(pregunta: string, filtros: Filtros, alEvento: (evento: EventoConsulta) => void, modo: Modo = 'normal') {
    const respuesta = await enviar('/api/consultas/stream', {
      method: 'POST',
      body: JSON.stringify({ pregunta, modo, ...filtrosActivos(filtros) }),
    });
    if (!respuesta.body) throw new ErrorApi(sesion.t.errorRed, 0);

    const lector = respuesta.body.pipeThrough(new TextDecoderStream()).getReader();
    let pendiente = '';
    for (;;) {
      const { value, done } = await lector.read();
      if (done) break;
      pendiente += value;
      const bloques = pendiente.split('\n\n');
      pendiente = bloques.pop() ?? '';
      for (const bloque of bloques) {
        const evento = /^event: (.+)$/m.exec(bloque)?.[1];
        const datos = /^data: (.+)$/m.exec(bloque)?.[1];
        if (evento && datos) alEvento({ evento, datos: JSON.parse(datos) } as EventoConsulta);
      }
    }
  },
};

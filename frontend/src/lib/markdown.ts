// Markdown del LLM a HTML seguro. Las marcas [F#] pasan a botones que llevan a su fuente.

import DOMPurify from 'dompurify';
import { marked } from 'marked';

export function aHtml(texto: string): string {
  // Se sanea antes de insertar los botones: el texto viene de documentos que no controlamos
  const seguro = DOMPurify.sanitize(marked.parse(texto, { async: false }));
  return seguro.replace(/\[F(\d+)\]/g, '<button type="button" class="cita" data-cita="F$1">F$1</button>');
}

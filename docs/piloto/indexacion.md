# Indexación

Cómo el corpus entra a la base: lectura, metadatos, exclusiones y actualización.

## Lectura y metadatos

- Se recorre `corpus/<proyecto>/**.md`.
- Metadatos del encabezado YAML.
- Autor original, último editor y fechas: del encabezado del corpus de prueba (campos `autor_original`, `ultimo_editor`, `fecha_creacion`, `fecha_modificacion`) o de `git log` si el corpus es un repositorio.

## Exclusiones

- Documentos `archivado` o `reemplazado`: no se indexan, o se marcan y se excluyen (RF11).

## Actualización

- Upsert por `hash_contenido`: solo se reprocesa lo que cambió.
- Un archivo borrado elimina sus fragmentos.
- Cada ejecución se registra para el panel: documentos, fragmentos, duración y hallazgos.

## Opcional

- El LLM puede sugerir `tipo` y `tema` a los documentos sin encabezado, restringido al vocabulario controlado.
- Si se implementa, cuidar el límite de solicitudes.

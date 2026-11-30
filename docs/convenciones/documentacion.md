# Documentación

Cómo se nombra, se arma y se escribe un documento. Vale para `docs/`, `README.md`, `AGENTS.md` y las skills.
Se lee igual de fácil por una persona y por un agente: por eso es simple.

## Nombres

- Archivo: sustantivo que dice qué es, en minúsculas, con guiones, sin tildes: `consulta.md`, `ciclo-seci.md`.
- Sin números, versiones ni fechas en el nombre. Excepción: carpetas de resultados `AAAA-MM-DD`.
- Carpeta: agrupa una sola cosa. Se crea cuando tiene algo que guardar.
- Un documento nuevo se enlaza en `docs/README.md`.

## Estructura

```markdown
# Título

Una o dos líneas: qué es y cuándo leerlo. Si otro documento manda sobre este, se enlaza aquí.

## Sección

Tablas, listas y comandos.
```

- El título dice lo mismo que el nombre del archivo.
- Secciones con sustantivos y sin numeración: así un enlace no se rompe al mover una sección.
- Dos niveles como máximo: `##` y `###`.
- Lo que se compara va en tabla. Los pasos, en lista numerada. El resto, en viñetas.
- Entre documentos, enlaces relativos: `[consulta](../piloto/consulta.md)`. Nunca «ver sección 5.11».
- Los identificadores del diseño se usan tal cual: RF1, RNF4, D7, CU3, S8, IO8.

## Redacción

- Español, frases cortas, voz directa. Una idea por línea o viñeta.
- Si se puede decir en 5 palabras, no usar 15.
- Sin introducciones, sin cierres, sin «en resumen».
- Sin emojis ni signos de exclamación.
- Negrita solo para lo que no se puede pasar por alto. Pocas por documento.
- Las palabras del proyecto, según [vocabulario.md](vocabulario.md).
- Primero lo que se sabe. Lo supuesto se marca `Supuesto:`. Lo pendiente va a `docs/registro/preguntas-abiertas.md`.
- Números con coma decimal y espacio de miles: `2,3 GB`, `S/ 101 700`. Fechas `AAAA-MM-DD`.

## Lectura para empezar

Quien llega al repo lee, en orden:

1. `README.md`: qué es y cómo levantarlo.
2. `AGENTS.md`: cómo se trabaja.
3. `docs/piloto/alcance.md`: qué se construye.
4. `docs/diseno/contexto.md`: el problema y la solución.
5. `docs/plan/tareas.md` y `docs/registro/bitacora.md`: en qué va el trabajo.

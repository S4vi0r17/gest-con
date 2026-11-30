# Plan de evaluación

Plan diseñado en el E4. Lo que se ejecuta está en [pruebas piloto](../piloto/pruebas.md).

## Conjunto de preguntas

- 20 a 30 preguntas, cada una en ES y EN, con su documento esperado.
- Algunas preguntas sin respuesta documentada, para comprobar la abstención.

## Métricas

| Métrica | Cómo se mide | Requisito |
|---|---|---|
| Recall@5 por idioma | % de preguntas cuyo documento esperado aparece en el top 5 | RNF7 |
| MRR@10 por idioma | Promedio de 1/posición (hasta 10) | RNF7 |
| Diferencia entre idiomas | Recall@5 ES − Recall@5 EN | RNF7 (≤ 10 p. p.) |
| Citas válidas | % de respuestas de una muestra cuyas citas respaldan lo afirmado | RNF1 (≥ 95 %) |
| Abstención correcta | % de preguntas sin respuesta en que el asistente lo indica | RNF1 |
| Pruebas de permisos | Usuarios con y sin acceso al mismo proyecto; ninguna fuga | RNF2 |
| Pruebas de secretos | Secretos sembrados; ninguno aparece | RNF3 |
| Latencia | Percentil 95 | RNF4 (≤ 15 s) |
| Satisfacción | Escala de 1 a 5 (se mide con usuarios en la semana 7) | E4, apartado 1.2 |

## Seguridad

Pruebas previstas antes del piloto:

- Permisos.
- Secretos sembrados.
- Inyección de instrucciones, con documentos que contienen órdenes dirigidas al modelo.

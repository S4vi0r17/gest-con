# Roles y casos de uso

Diseño de los entregables 1 a 5. No se contradice: un cambio en el piloto va a [adaptaciones](../piloto/adaptaciones.md).

## Roles del negocio

| Rol | Rasgo |
|---|---|
| Ingeniero de IT Delivery | Experto, poco tiempo |
| Practicante | Principal consumidor |
| Responsable de formación | — |
| Gestor de proyecto | — |
| Equipo de la casa matriz | Trabaja en inglés |
| Operadora | Cliente; otorga permisos |

La solución agrega dos roles: administrador del conocimiento y responsable por repositorio.

## Casos de uso

| Código | Caso de uso | Rol | Resultado |
|---|---|---|---|
| CU1 | Consultar cómo se realiza una tarea técnica | Practicante o ingeniero | Respuesta en su idioma con enlace al documento |
| CU2 | Consultar documentación en otro idioma | Casa matriz | Respuesta en inglés con acceso al original |
| CU3 | Conocer estado y bloqueos de un proyecto | Gestor | Resumen basado en la documentación |
| CU4 | Iniciar la lectura de un proyecto nuevo | Practicante y responsable de formación | Ruta de lectura sugerida (menor prioridad del piloto) |

## Roles de la solución

| Rol | Qué hace |
|---|---|
| Usuario | Consulta, valora y reporta; ve lo autorizado |
| Responsable por repositorio | Owner o Maintainer; recibe avisos de secretos y reportes |
| Administrador del conocimiento | Panel completo, etiquetas y glosario |
| Cuenta de servicio | Solo lectura; indexa |

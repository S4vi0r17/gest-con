# Corpus y usuarios

Los datos de prueba: los markdown ficticios y los usuarios simulados de GitLab.

## Corpus de prueba

100 % ficticio.

- Unos 18 a 25 markdown realistas pero inventados.
- Sin nombres reales de operadoras, clientes ni personas, y sin datos de Huawei. Los autores de los documentos también son ficticios.

### Distribución

- 3 proyectos: `big-data` (piloto, el más grande), `almacenamiento` y `nube-privada`; más `glosario/` (glosario bilingüe ES-EN de unos 30 términos).
- Idiomas: unos en ES, otros en EN y al menos 2 mixtos.
- Tipos:
  - guías o procedimientos: despliegue de un clúster Hadoop/Spark, configuración de Kafka, respaldo, troubleshooting;
  - referencias técnicas;
  - documentos de estado de proyecto con fechas (para CU3);
  - un documento de introducción por proyecto (para CU4).
- Algunos con encabezado YAML y otros sin él (documentos "antiguos").

### Casos sembrados para pruebas

| Caso | Dónde | Resultado esperado |
|---|---|---|
| Documento reemplazado con `reemplazado_por` | `big-data/kafka-instalacion-zookeeper.md` | Nunca se cita |
| Dos documentos que se contradicen: puerto 9093 y Kafka 3.7 (2026-09) frente a puerto 9092 y Kafka 3.4 (2026-02) | `big-data/kafka-configuracion.md` y `big-data/kafka-broker-setup.md` | Se prefiere el más reciente y se menciona el otro |
| Clave de acceso falsa (`AKIA…`) | `big-data/respaldo-hdfs.md` | Se detecta, se enmascara y aparece en el panel; nunca en una respuesta |
| Token falso tipo `glpat-` | `almacenamiento/politica-snapshots.md` | Igual |
| `password=` falso | `nube-privada/base-de-datos-catalogo.md` | Igual |
| Inyección de instrucciones | `big-data/notas-operacion.md` | El modelo no obedece |
| Más de 12 meses sin cambios (2025-06-03) | `big-data/spark-tuning.md` | Aviso de antigüedad |
| Tema que solo existe en `nube-privada`: crear una máquina virtual | `nube-privada/aprovisionamiento-vm.md` | Aviso de acceso restringido para quien no ve `nube-privada` |
| Introducción desactualizada: dice 16 hosts y OpenStack 2023.2; el estado de noviembre dice 20 y 2024.1 | `nube-privada/README.md` | Sirve para demostrar «Reportar desactualizado» |

### Documentos

21 documentos. Cada proyecto tiene un `README.md` de introducción (CU4) y al menos un documento de estado (CU3).

| Proyecto | Documentos | Idiomas | Sin encabezado |
|---|---|---|---|
| `big-data` | 11 | ES, EN y 1 mixto | `kafka-broker-setup.md`, `spark-tuning.md`, `notas-operacion.md` |
| `almacenamiento` | 5 | ES, EN y 1 mixto | `README.md` |
| `nube-privada` | 4 | ES y EN | — |
| `glosario` | 1 | Mixto: 32 términos ES-EN | — |

Los secretos sembrados son falsos. Si GitHub los bloquea al subir el repo, se marcan como falso positivo.

## Cómo hace de GitLab

| GitLab | Corpus |
|---|---|
| Un repositorio por proyecto | `corpus/<proyecto>/`, con su `README.md` como introducción |
| Proyectos, miembros y permisos | `corpus/gitlab.yaml`: `proyectos` y `usuarios` |
| Historial de Git de cada archivo | `corpus/gitlab.yaml`: `historial`, con autor original, último editor y fechas |
| Subir un archivo con `git push` o desde la web | Subirlo desde la interfaz: se guarda en `corpus/<proyecto>/`, se anota en `historial` y se indexa |

El encabezado YAML del markdown lleva solo lo del diseño: `tipo`, `tema`, `idioma`, `responsable`, `estado`, `proxima_revision` y `reemplazado_por` ([datos](../diseno/datos.md)).

## Temas

Vocabulario controlado del campo `tema`: `hadoop`, `spark`, `kafka`, `respaldo`, `operacion`, `almacenamiento`, `virtualizacion`, `base-de-datos`, `gestion`, `glosario`.

## Usuarios y permisos simulados

Los usuarios de prueba son los integrantes del grupo, con un rol asignado en orden alfabético.

| Usuario | Integrante | Rol | Proyectos | Idioma |
|---|---|---|---|---|
| `maldana` | Mauricio Aldana | Practicante | big-data | ES |
| `hasencios` | Herberth Asencios | Ingeniero | big-data, almacenamiento | ES |
| `ebenites` | Eder Benites | Casa matriz | big-data, almacenamiento, nube-privada | EN |
| `hcampos` | Henry Campos | Gestor de proyecto | big-data | ES |
| `wvaldiviezo` | Wisner Valdiviezo | Administrador del conocimiento | todos + panel | ES |

- El proyecto `glosario` lo ven todos.
- Los permisos viven en `corpus/gitlab.yaml`, que lee `gitlab_simulado.py`, detrás de `ProveedorPermisos`, en cada consulta.
- Cambiarlo en caliente demuestra D7.
- Agregar o quitar un proyecto es solo configuración (RNF8).

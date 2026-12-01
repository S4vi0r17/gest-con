---
tipo: guia
tema: hadoop
idioma: es
responsable: rquispe
estado: vigente
proxima_revision: 2027-01-15
reemplazado_por:
---

# Proyecto Big Data

Plataforma de datos para la operadora: recibe los registros de uso de la red (CDR y eventos de sondas), los procesa y deja reportes diarios para las áreas de calidad y facturación.

## Arquitectura en una línea

Las sondas publican eventos en Kafka → Spark los procesa en el clúster Hadoop `bd-prod` → los resultados quedan en HDFS y en tablas Hive que consulta el equipo de reportes.

## Componentes

| Componente | Versión | Nodos |
|---|---|---|
| Hadoop (HDFS y YARN) | 3.3.6 | `bd-nn01`, `bd-nn02` (NameNode en alta disponibilidad) y `bd-dn01` a `bd-dn06` |
| Spark | 3.5.1 | Sobre YARN |
| Kafka | 3.7 (modo KRaft) | `bd-kf01` a `bd-kf03` |
| Hive | 3.1.3 | `bd-edge01` |

El nodo `bd-edge01` es el punto de entrada: desde ahí se lanzan los trabajos y se usan los clientes.

## Por dónde empezar

1. Leer este documento.
2. `despliegue-cluster-hadoop.md`: cómo se armó el clúster y qué puertos usa.
3. `kafka-configuracion.md`: cómo llegan los eventos.
4. `troubleshooting-yarn.md`: los errores que más aparecen.
5. `respaldo-hdfs.md`: qué se respalda y cómo se restaura.
6. El último `estado-AAAA-MM.md`: en qué va el proyecto.

## Contactos

- Líder técnico: `rquispe`.
- Kafka y flujos de ingesta: `jrios`.
- Respaldos y operación diaria: `aflores`.

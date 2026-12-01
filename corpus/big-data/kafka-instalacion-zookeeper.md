---
tipo: guia
tema: kafka
idioma: es
responsable: jrios
estado: reemplazado
proxima_revision:
reemplazado_por: kafka-configuracion.md
---

# Instalación de Kafka con ZooKeeper

Instalación original de Kafka 2.8 con ZooKeeper, de abril de 2025.

## Instalación

1. Instalar ZooKeeper 3.6 en `bd-kf01`, `bd-kf02` y `bd-kf03`.
2. Instalar Kafka 2.8 en los mismos nodos.
3. Configurar `zookeeper.connect=bd-kf01:2181,bd-kf02:2181,bd-kf03:2181`.

## Puertos

- Clientes: 9091.
- ZooKeeper: 2181.

## Tópicos

Los tópicos se crean con `--zookeeper bd-kf01:2181`, opción que ya no existe en las versiones nuevas.

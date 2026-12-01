---
tipo: guia
tema: kafka
idioma: es
responsable: jrios
estado: vigente
proxima_revision: 2027-03-01
reemplazado_por:
---

# Configuración de Kafka

Configuración vigente de los brokers de Kafka del proyecto Big Data después de la migración a KRaft de septiembre de 2026.

## Versión y modo

- Kafka 3.7 en modo KRaft: ya no se usa ZooKeeper.
- Tres brokers: `bd-kf01`, `bd-kf02` y `bd-kf03`. Los tres también son controladores.

## Puertos

| Listener | Puerto | Uso |
|---|---|---|
| `SASL_SSL` | 9093 | Productores y consumidores. Es el único puerto abierto para las sondas |
| `CONTROLLER` | 9094 | Comunicación entre controladores KRaft |

El puerto 9092 sin cifrado quedó cerrado en el firewall desde la migración.

## Tópicos principales

| Tópico | Particiones | Retención |
|---|---|---|
| `cdr-voz` | 24 | 3 días |
| `cdr-datos` | 48 | 3 días |
| `eventos-sondas` | 24 | 1 día |

Factor de replicación: 3 en todos. `min.insync.replicas`: 2.

## Crear un tópico

```bash
kafka-topics.sh --bootstrap-server bd-kf01:9093 \
  --command-config /opt/kafka/config/cliente-sasl.properties \
  --create --topic nombre-del-topico --partitions 12 --replication-factor 3
```

## Verificar el estado

```bash
kafka-metadata-quorum.sh --bootstrap-server bd-kf01:9093 \
  --command-config /opt/kafka/config/cliente-sasl.properties describe --status
```

El campo `LeaderId` debe mostrar uno de los tres brokers y `MaxFollowerLag` debe estar cerca de 0.

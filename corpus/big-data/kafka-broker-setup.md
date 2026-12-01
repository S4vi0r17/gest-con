# Kafka broker setup

Notes from the headquarters team for setting up the Big Data Kafka brokers.

## Version

We run Kafka 3.4 with a three-node ZooKeeper ensemble on the same hosts as the brokers (`bd-kf01`, `bd-kf02`, `bd-kf03`).

## Listeners

- Clients connect on port 9092 (`PLAINTEXT`) inside the cluster network.
- The probes use the same port.
- ZooKeeper listens on port 2181.

## Broker settings

```properties
num.partitions=12
default.replication.factor=3
min.insync.replicas=2
log.retention.hours=72
```

## Health check

```bash
kafka-broker-api-versions.sh --bootstrap-server bd-kf01:9092
```

If a broker does not answer, check its log in `/var/log/kafka/server.log` and restart it with `systemctl restart kafka`.

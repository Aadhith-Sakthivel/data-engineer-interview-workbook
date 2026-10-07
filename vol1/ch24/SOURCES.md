# Chapter 24 sources

Apache Kafka 4.3.1 documentation, as shipped in the release tarball
(kafka_2.13-4.3.1-site-docs.tgz; the tarball's SHA-512 was checked against
archive.apache.org/dist/kafka/4.3.1/). Online: https://kafka.apache.org/43/

- getting-started/introduction.md: event definition, the three capabilities, per-partition ordering, events not deleted after consumption
- getting-started/upgrade.md: 4.0 removed ZooKeeper (KRaft only); KIP-848 consumer protocol GA in 4.0; share groups (KIP-932) production-ready in 4.2
- design/design.md: producer load balancing; consumer position; share consumer; replication, ISR, committed messages, acks/min.insync.replicas, unclean election; log compaction guarantees
- operations/kraft.md: process.roles, combined mode not recommended for critical deployments, controller majority
- operations/eligible-leader-replicas.md: ELR enabled by default on new clusters from 4.1
- operations/consumer-rebalance-protocol.md: server-side assignors (uniform default)
- operations/basic-kafka-operations.md: partitions can't be reduced; key distribution changes when partitions are added
- implementation/distribution.md: committed offsets in the compacted __consumer_offsets topic
- generated/*_config.html: defaults for acks, enable.idempotence, partitioner.class, min.insync.replicas, retention.ms, retention.bytes, cleanup.policy, delete.retention.ms, segment.bytes, message.timestamp.type, unclean.leader.election.enable, replica.lag.time.max.ms, group.protocol, auto.offset.reset

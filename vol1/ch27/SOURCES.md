# Chapter 27 sources (read 4 October 2026)

All from the Apache Kafka 4.3.1 release documentation (site-docs bundled with
kafka_2.13-4.3.1.tgz, SHA-512 verified):

- kafka-connect/user-guide.md: standalone vs distributed, internal topics
  ("must not conflict"), tasks.max ("may create fewer tasks"), offsets REST API
  (KIP-875; "depends on the connector implementation"), FileStream connectors
  ("meant for use in standalone mode"), transforms ("lightweight
  message-at-a-time modifications"), config providers, REST endpoints
- kafka-connect/connector-development-guide.md: ErrantRecordReporter
- generated/connect_config.html: offset.storage.partitions (25),
  status.storage.partitions (5), scheduled.rebalance.max.delay.ms (300000),
  exactly.once.source.support (disabled), listeners
- generated/sink_connector_config.html: errors.tolerance,
  errors.retry.timeout, errors.deadletterqueue.* (DLQ scope quotation)
- generated/connect_transforms.html: Cast, Filter, InsertField, MaskField,
  RegexRouter, ReplaceField
- generated/connect_rest.yaml: restart?includeTasks&onlyFailed

Runtime: Apache Kafka 4.3.1, 3-node KRaft cluster (auto-create off), one
distributed Connect worker, connect-file-4.3.1.jar only. Run with
`python3 run_ch27.py OUT.json` (needs Kafka 4.3.1, jq, curl).

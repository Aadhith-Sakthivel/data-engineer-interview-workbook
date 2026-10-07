# Chapter 26 sources (read 3 October 2026)

- Apache Kafka 4.3.1 documentation (release site-docs): design.md "Message Delivery Semantics" and "Using Transactions";
  operations/transaction-protocol.md (KIP-890, transaction.version); generated/consumer_config.html (Java isolation.level default)
- librdkafka 2.15.1 CONFIGURATION.md: isolation.level (default read_committed), transactional.id, transaction.timeout.ms (60000)
  https://github.com/confluentinc/librdkafka/blob/v2.15.1/CONFIGURATION.md
- Apache Avro 1.12.2 specification, "Schema Resolution" and "Aliases":
  https://github.com/apache/avro/blob/release-1.12.2/doc/content/en/docs/%2B%2Bversion%2B%2B/Specification/_index.md
- Apache Avro Python 1.12.2: avro.compatibility.ReaderWriterCompatibilityChecker
- Confluent Schema Registry v8.3.2 source (https://github.com/confluentinc/schema-registry/tree/v8.3.2):
  CompatibilityLevel.java (levels), CompatibilityChecker.java (direction comments), SchemaRegistryConfig.java
  (schema.compatibility.level default "backward"), AbstractKafkaSchemaSerDeConfig.java (auto.register.schemas default
  true; subject strategy default AssociatedNameStrategy; schema-ID serializer default prefix), AssociatedNameStrategy.java
  (fallback TopicNameStrategy: <topic>-key / <topic>-value), SchemaId.java (magic bytes, 4-byte ID, header names)

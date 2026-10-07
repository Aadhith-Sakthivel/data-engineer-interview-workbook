# Chapter 25 sources (read 3 October 2026)

- librdkafka 2.15.1 configuration reference: https://github.com/confluentinc/librdkafka/blob/v2.15.1/CONFIGURATION.md
  (acks, enable.idempotence, partitioner, linger.ms, message.timeout.ms/delivery.timeout.ms, request.timeout.ms,
  retries, max.in.flight, queue.buffering.*, message.max.bytes, enable.auto.commit, auto.commit.interval.ms,
  enable.auto.offset.store, max.poll.interval.ms, session.timeout.ms, heartbeat.interval.ms, auto.offset.reset,
  partition.assignment.strategy, group.protocol, queued.max.messages.kbytes)
- confluent-kafka 2.15.1 API docstrings: Producer.produce/flush/poll; Consumer.poll/consume/commit/close/store_offsets/pause
- Apache Kafka 4.3.1 documentation (release site-docs): design.md (idempotent producer IDs and sequence numbers;
  consumer position), generated/producer_config.html (Java enable.idempotence, linger.ms), consumer_config.html
  (Java poll/max.poll.records), protocol_errors.html (NOT_ENOUGH_REPLICAS retriable)

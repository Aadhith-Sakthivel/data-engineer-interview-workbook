#!/bin/bash
# 3-node combined-mode KRaft cluster on localhost (Kafka 4.3.1).
# Usage: cluster.sh format|start|stop|stopnode N|startnode N
: "${KAFKA_HOME:?Set KAFKA_HOME to your Apache Kafka 4.3.1 directory}"
K=$KAFKA_HOME
# Cluster data (logs, node configs). WARNING: "format" deletes this directory.
D=${KAFKA_DATA_DIR:-${TMPDIR:-/tmp}/dewb-kafka-data}
VOTERS="1@localhost:19093,2@localhost:29093,3@localhost:39093"
cfg() {
  n=$1
  cat > $D/node$n.properties <<P
process.roles=broker,controller
node.id=$n
controller.quorum.voters=$VOTERS
listeners=PLAINTEXT://localhost:${n}9092,CONTROLLER://localhost:${n}9093
advertised.listeners=PLAINTEXT://localhost:${n}9092
inter.broker.listener.name=PLAINTEXT
controller.listener.names=CONTROLLER
listener.security.protocol.map=CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT
log.dirs=$D/logs$n
num.partitions=1
offsets.topic.replication.factor=3
transaction.state.log.replication.factor=3
transaction.state.log.min.isr=2
share.coordinator.state.topic.replication.factor=3
share.coordinator.state.topic.min.isr=2
group.initial.rebalance.delay.ms=0
auto.create.topics.enable=false
log.retention.check.interval.ms=5000
log.cleaner.backoff.ms=1000
P
}
case $1 in
format)
  rm -rf $D; mkdir -p $D
  CID=$($K/bin/kafka-storage.sh random-uuid)
  for n in 1 2 3; do cfg $n
    $K/bin/kafka-storage.sh format -t $CID -c $D/node$n.properties >/dev/null
  done; echo formatted $CID ;;
start) for n in 1 2 3; do $0 startnode $n; done ;;
startnode)
  LOG_DIR=$D/srvlog$2 KAFKA_HEAP_OPTS="-Xmx384m -Xms256m" \
    $K/bin/kafka-server-start.sh -daemon $D/node$2.properties ;;
stopnode)
  pkill -f "$D/node$2.properties" ;;
stop) for n in 1 2 3; do pkill -f "$D/node$n.properties"; done ;;
esac

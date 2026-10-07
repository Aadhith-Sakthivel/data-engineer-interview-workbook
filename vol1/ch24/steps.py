# Chapter 24 steps: bash snippets run in order against a fresh
# 3-node KRaft cluster (Kafka 4.3.1, combined mode, localhost).
# Each entry: (name, command shown in the book, hidden setup run
# before it and not shown: node stops/starts and waits).
WAIT_COMPACTED = r"""
for i in $(seq 1 40); do
  f=$(kafka-console-consumer.sh --bootstrap-server $B \
      --topic prefs --from-beginning --max-messages 1 \
      --timeout-ms 5000 --formatter-property print.offset=true)
  case "$f" in Offset:0*) sleep 2 ;; *) break ;; esac
done"""

STEPS = [
("q283_create", r"""
kafka-topics.sh --bootstrap-server $B --create \
  --topic orders --replica-assignment 1:2:3,2:3:1,3:1:2
""", ''),
("q283_describe", r"""
kafka-topics.sh --bootstrap-server $B --describe \
  --topic orders | awk '/Partition:/ {print "partition",
  $4, "leader", $6, "replicas", $8, "isr", $10}'
""", 'sleep 2'),
("q284_produce", r"""
printf '%s\n' c42:placed c7:placed c42:paid \
  c19:placed c42:shipped |
kafka-console-producer.sh --bootstrap-server $B \
  --topic orders --reader-property parse.key=true \
  --reader-property key.separator=:
""", ''),
("q284_consume", r"""
kafka-console-consumer.sh --bootstrap-server $B \
  --topic orders --from-beginning --max-messages 5 \
  --formatter-property print.partition=true \
  --formatter-property print.offset=true \
  --formatter-property print.key=true | sort
""", 'sleep 1'),
("q284_offsets", r"""
kafka-get-offsets.sh --bootstrap-server $B --topic orders
""", ""),
("q282_headers", r"""
printf 'source:web,v:1\tc42\tcancelled\n' |
kafka-console-producer.sh --bootstrap-server $B \
  --topic orders --reader-property parse.key=true \
  --reader-property parse.headers=true
printf 'c7\tNULL\n' |
kafka-console-producer.sh --bootstrap-server $B \
  --topic orders --reader-property parse.key=true \
  --reader-property null.marker=NULL
""", ""),
("q282_read", r"""
kafka-console-consumer.sh --bootstrap-server $B \
  --topic orders --partition 0 --offset 4 \
  --max-messages 1 \
  --formatter-property print.timestamp=true \
  --formatter-property print.headers=true \
  --formatter-property print.key=true
kafka-console-consumer.sh --bootstrap-server $B \
  --topic orders --partition 2 --offset 1 \
  --max-messages 1 --formatter-property print.key=true \
  --formatter-property null.literal='<null>'
""", 'sleep 1'),
("q284_keyless", r"""
kafka-topics.sh --bootstrap-server $B --create \
  --topic clicks --partitions 3 --replication-factor 3
seq 1 6 | kafka-console-producer.sh \
  --bootstrap-server $B --topic clicks
kafka-get-offsets.sh --bootstrap-server $B --topic clicks |
  awk -F: '{n += $3} END {print "records:", n}'
""", ""),
("q285_quorum", r"""
kafka-metadata-quorum.sh --bootstrap-server $B \
  describe --replication |
  awk 'NR > 1 {print "node", $1, $NF}'
""", ""),
("q287_groups", r"""
start() { kafka-console-consumer.sh --bootstrap-server $B \
  --topic orders --group g-billing > /dev/null 2>&1 & }
members() { kafka-consumer-groups.sh --bootstrap-server $B \
  --describe --group g-billing --members |
  awk '$NF ~ /^[0-9]+$/ {print $NF}' | sort | tr '\n' ' '
  echo "<- partitions per member"; }
start; start; sleep 10; members
start; start; sleep 20; members
kill $(jobs -p)
""", ""),
("q288_commit", r"""
kafka-consumer-groups.sh --bootstrap-server $B \
  --group g-audit --topic orders:0 --reset-offsets \
  --to-offset 2 --execute > /dev/null
kafka-consumer-groups.sh --bootstrap-server $B \
  --describe --group g-audit 2>/dev/null |
  awk '$3 ~ /^[0-9]+$/ {print "partition", $3,
  "committed", $4, "log-end", $5, "lag", $6}'
""", ""),
("q291_two_groups", r"""
for g in g-analytics g-fraud; do
  kafka-console-consumer.sh --bootstrap-server $B \
    --topic orders --group $g --from-beginning \
    --timeout-ms 8000 | wc -l | sed "s/^/$g read /"
done
""", ""),
("q291_replay", r"""
kafka-consumer-groups.sh --bootstrap-server $B \
  --group g-analytics --all-topics --reset-offsets \
  --to-earliest --execute > /dev/null
kafka-console-consumer.sh --bootstrap-server $B \
  --topic orders --group g-analytics --timeout-ms 8000 |
  wc -l | sed 's/^/g-analytics re-read /'
""", ""),
("q286_setup", r"""
kafka-topics.sh --bootstrap-server $B --create \
  --topic payments --replica-assignment 2:3 \
  --config min.insync.replicas=2 > /dev/null
echo p1:100 | kafka-console-producer.sh \
  --bootstrap-server $B --topic payments \
  --reader-property parse.key=true \
  --reader-property key.separator=: \
  --command-property acks=all && echo "acks=all: ok"
""", ''),
("q286_stop", r"""
kafka-topics.sh --bootstrap-server $B --describe \
  --topic payments,orders | awk '/Partition:/ {print $2,
  "p" $4, "leader", $6, "isr", $10}'
""", 'sleep 2; cluster.sh stopnode 3; sleep 15'),
("q286_write", r"""
echo p2:200 | kafka-console-producer.sh \
  --bootstrap-server $B --topic payments \
  --reader-property parse.key=true \
  --reader-property key.separator=: \
  --command-property acks=all \
  --command-property delivery.timeout.ms=5000 \
  --command-property request.timeout.ms=4000 2>&1 |
  grep -o 'NotEnoughReplicas[A-Za-z]*' | sort -u
echo p3:300 | kafka-console-producer.sh \
  --bootstrap-server $B --topic payments \
  --reader-property parse.key=true \
  --reader-property key.separator=: \
  --command-property acks=1 && echo "acks=1: ok"
""", ""),
("q286_restart", r"""
kafka-topics.sh --bootstrap-server $B --describe \
  --topic payments | awk '/Partition:/ {print $2,
  "p" $4, "leader", $6, "isr", $10}'
""", "cluster.sh startnode 3; sleep 25"),
("q289_compact", r"""
kafka-topics.sh --bootstrap-server $B --create \
  --topic prefs --partitions 1 --replication-factor 3 \
  --config cleanup.policy=compact \
  --config segment.ms=100 \
  --config min.cleanable.dirty.ratio=0.01 > /dev/null
printf '%s\n' u1:email u2:email u1:sms u3:email u2:NULL |
kafka-console-producer.sh --bootstrap-server $B \
  --topic prefs --reader-property parse.key=true \
  --reader-property key.separator=: \
  --reader-property null.marker=NULL
sleep 2
echo u4:email | kafka-console-producer.sh \
  --bootstrap-server $B --topic prefs \
  --reader-property parse.key=true \
  --reader-property key.separator=:
""", ""),
("q289_read", r"""
kafka-console-consumer.sh --bootstrap-server $B \
  --topic prefs --from-beginning --timeout-ms 5000 \
  --formatter-property print.offset=true \
  --formatter-property print.key=true \
  --formatter-property null.literal='<null>'
""", WAIT_COMPACTED),
("q289_retention", r"""
kafka-topics.sh --bootstrap-server $B --create \
  --topic logs --partitions 1 --replication-factor 3 \
  --config retention.ms=5000 --config segment.ms=1000 \
  > /dev/null
seq 1 3 | kafka-console-producer.sh \
  --bootstrap-server $B --topic logs
sleep 2
echo 4 | kafka-console-producer.sh \
  --bootstrap-server $B --topic logs
sleep 20
for t in -2 -1; do
  kafka-get-offsets.sh --bootstrap-server $B \
    --topic logs --time $t
done
""", ""),
]

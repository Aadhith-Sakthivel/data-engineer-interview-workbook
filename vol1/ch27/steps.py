# Chapter 27 steps: (name, command shown in the book, hidden setup).
# Run in order against a fresh 3-node Kafka 4.3.1 cluster and one
# distributed Connect worker (connect.properties). B, C, D are set.
START = r"""
connect-distributed.sh -daemon $PWD/connect.properties
for i in $(seq 1 60); do curl -s $C/ > /dev/null && break; sleep 2; done
sleep 5"""
STEPS = [
("q313_worker", r"""
curl -s $C/ | jq -c '{version}'
kafka-topics.sh --bootstrap-server $B --describe \
  --topic connect-configs,connect-offsets,connect-status |
  awk '/PartitionCount/ {c = $10; sub(/.*,/, "", c)
       print $2, "partitions", $6, "rf", $8, c}' | sort
""", START),
("q314_source", r"""
printf '%s\n' '{"id":1,"email":"a@example.com","amt":5}' \
  '{"id":2,"email":"b@example.com","amt":7}' > $D/orders.txt
kafka-topics.sh --bootstrap-server $B --create --topic orders \
  --partitions 3 --replication-factor 3 > /dev/null
cat > src.json <<EOF
{"connector.class": "FileStreamSource", "tasks.max": "4",
 "file": "$D/orders.txt", "topic": "orders",
 "value.converter":
   "org.apache.kafka.connect.storage.StringConverter"}
EOF
curl -s -X PUT -H 'Content-Type: application/json' \
  -d @src.json $C/connectors/orders-src/config > /dev/null
sleep 8
curl -s $C/connectors/orders-src/status |
  jq -c '{connector: .connector.state, tasks: [.tasks[].state]}'
""", ""),
("q314_sink", r"""
cat > sink.json <<EOF
{"connector.class": "FileStreamSink", "tasks.max": "5",
 "topics": "orders", "file": "$D/out.txt",
 "value.converter":
   "org.apache.kafka.connect.storage.StringConverter"}
EOF
curl -s -X PUT -H 'Content-Type: application/json' \
  -d @sink.json $C/connectors/orders-sink/config > /dev/null
sleep 12
curl -s $C/connectors/orders-sink/status |
  jq -c '[.tasks[].state]'
kafka-consumer-groups.sh --bootstrap-server $B --describe \
  --group connect-orders-sink --members |
  awk '$NF ~ /^[0-9]+$/ {print $NF}' | sort | tr '\n' ' '
echo "<- partitions per sink task"
""", ""),
("q315_offsets", r"""
curl -s $C/connectors/orders-src/offsets | jq -c '.offsets[] |
  {file: .partition.filename, position: .offset.position}'
echo '{"id":3,"email":"c@example.com","amt":9}' >> $D/orders.txt
sleep 6
curl -s $C/connectors/orders-src/offsets |
  jq -c '.offsets[].offset'
""", ""),
("q315_restart", r"""
curl -s -X POST -o /dev/null \
  "$C/connectors/orders-src/restart?includeTasks=true"
sleep 8
echo '{"id":4,"email":"d@example.com","amt":2}' >> $D/orders.txt
sleep 6
kafka-get-offsets.sh --bootstrap-server $B --topic orders |
  awk -F: '{n += $3} END {print "records in topic:", n}'
""", ""),
("q315_reset", r"""
curl -s -X PUT -o /dev/null $C/connectors/orders-src/stop
sleep 4
cat > reset.json <<EOF
{"offsets": [{"partition": {"filename": "$D/orders.txt"},
              "offset": {"position": 0}}]}
EOF
curl -s -X PATCH -H 'Content-Type: application/json' \
  -d @reset.json $C/connectors/orders-src/offsets |
  jq -r .message
curl -s -X PUT -o /dev/null $C/connectors/orders-src/resume
sleep 10
kafka-get-offsets.sh --bootstrap-server $B --topic orders |
  awk -F: '{n += $3} END {print "records in topic:", n}'
""", ""),
("q316_dlq", r"""
kafka-topics.sh --bootstrap-server $B --create \
  --topic payments --partitions 1 --replication-factor 3 \
  > /dev/null
printf '%s\n' '{"id":1,"amt":5}' 'not-json' '{"id":2,"amt":7}' |
  kafka-console-producer.sh --bootstrap-server $B \
    --topic payments
cat > dlq.json <<EOF
{"connector.class": "FileStreamSink", "topics": "payments",
 "file": "$D/payments.txt",
 "errors.tolerance": "all",
 "errors.deadletterqueue.topic.name": "payments-dlq",
 "errors.deadletterqueue.context.headers.enable": "true"}
EOF
curl -s -X PUT -H 'Content-Type: application/json' \
  -d @dlq.json $C/connectors/pay-sink/config > /dev/null
sleep 12
cat $D/payments.txt
kafka-console-consumer.sh --bootstrap-server $B \
  --topic payments-dlq --from-beginning --max-messages 1 \
  --formatter-property print.headers=true 2>/dev/null |
  tr ',' '\n' |
  grep -E 'errors\.(offset|stage|exception.class)' |
  sed 's/:org\.apache\.kafka\.connect\.errors\./: /'
""", ""),
("q316_down", r"""
cat > down.json <<EOF
{"connector.class": "FileStreamSink", "topics": "orders",
 "file": "$D/missing-dir/out.txt",
 "errors.tolerance": "all",
 "errors.deadletterqueue.topic.name": "orders-dlq"}
EOF
curl -s -X PUT -H 'Content-Type: application/json' \
  -d @down.json $C/connectors/down-sink/config > /dev/null
sleep 12
curl -s $C/connectors/down-sink/status |
  jq -c '{connector: .connector.state, task: .tasks[0].state}'
curl -s $C/connectors/down-sink/status |
  jq -r '.tasks[0].trace' |
  grep '^Caused by' | fold -s -w 64
kafka-get-offsets.sh --bootstrap-server $B --topic orders-dlq
""", ""),
("q317_smt", r"""
cat > mask.json <<EOF
{"connector.class": "FileStreamSink", "topics": "orders",
 "file": "$D/masked.txt",
 "transforms": "mask,tag",
 "transforms.mask.type":
   "org.apache.kafka.connect.transforms.MaskField\$Value",
 "transforms.mask.fields": "email",
 "transforms.mask.replacement": "***",
 "transforms.tag.type":
   "org.apache.kafka.connect.transforms.InsertField\$Value",
 "transforms.tag.static.field": "source",
 "transforms.tag.static.value": "orders-file"}
EOF
curl -s -X PUT -H 'Content-Type: application/json' \
  -d @mask.json $C/connectors/mask-sink/config > /dev/null
sleep 12
sort $D/masked.txt | uniq -c
""", ""),
("q318_validate", r"""
cat > bad.json <<EOF
{"name": "x", "connector.class": "FileStreamSink",
 "tasks.max": "0", "topics": "orders", "topics.regex": "o.*"}
EOF
curl -s -X PUT -H 'Content-Type: application/json' \
  -d @bad.json \
  $C/connector-plugins/FileStreamSink/config/validate |
  jq -r '"errors: \(.error_count)", (.configs[].value |
    select(.errors | length > 0) |
    "\(.name): \(.errors[0])")' |
  fold -s -w 64
""", ""),
("q318_pause", r"""
for op in pause resume; do
  curl -s -X PUT -o /dev/null $C/connectors/mask-sink/$op
  sleep 4
  curl -s $C/connectors/mask-sink/status |
    jq -r '[.connector.state, .tasks[].state] | join(" ")'
done
""", ""),
("q319_fail", r"""
cat > strict.json <<EOF
{"connector.class": "FileStreamSink", "topics": "payments",
 "file": "$D/strict.txt"}
EOF
curl -s -X PUT -H 'Content-Type: application/json' \
  -d @strict.json $C/connectors/pay-strict/config > /dev/null
sleep 12
curl -s $C/connectors/pay-strict/status |
  jq -c '{connector: .connector.state, task: .tasks[0].state}'
curl -s $C/connectors/pay-strict/status |
  jq -r '.tasks[0].trace' |
  grep -E '^(org|Caused)' | head -2 | fold -s -w 64
grep 'pay-strict' $LOGS/connect.log | grep -c ERROR
kafka-consumer-groups.sh --bootstrap-server $B --describe \
  --group connect-pay-strict 2>&1 | grep -v '^$'
wc -c < $D/strict.txt
""", ""),
("q319_fix", r"""
cat > fix.json <<EOF
{"errors.tolerance": "all",
 "errors.deadletterqueue.topic.name": "payments-dlq",
 "errors.deadletterqueue.context.headers.enable": "true"}
EOF
curl -s -X PATCH -H 'Content-Type: application/json' \
  -d @fix.json $C/connectors/pay-strict/config > /dev/null
sleep 12
curl -s $C/connectors/pay-strict/status |
  jq -c '{connector: .connector.state, task: .tasks[0].state}'
cat $D/strict.txt
kafka-get-offsets.sh --bootstrap-server $B --topic payments-dlq
""", ""),
("q320_secrets", r"""
printf 'sink.path=%s\ndb.password=%s\n' "$D/secure.txt" \
  not-a-real-secret > $D/secrets.properties
cat > secure.json <<EOF
{"connector.class": "FileStreamSink", "topics": "orders",
 "file": "\${file:$D/secrets.properties:sink.path}",
 "demo.password": "\${file:$D/secrets.properties:db.password}"}
EOF
curl -s -X PUT -H 'Content-Type: application/json' \
  -d @secure.json $C/connectors/secure-sink/config > /dev/null
sleep 12
curl -s $C/connectors/secure-sink/config |
  jq -r '."demo.password"'
wc -l < $D/secure.txt
grep -c not-a-real-secret $LOGS/connect.log
kafka-console-consumer.sh --bootstrap-server $B \
  --topic connect-configs --from-beginning --timeout-ms 5000 \
  2>/dev/null | grep -c not-a-real-secret
""", ""),
("q320_lag", r"""
for g in connect-pay-sink connect-pay-strict; do
  kafka-consumer-groups.sh --bootstrap-server $B --describe \
    --group $g 2>/dev/null | awk -v g=$g '$3 ~ /^[0-9]+$/ {
    print g, "p" $3, "committed", $4, "end", $5, "lag", $6}'
done
""", ""),
]

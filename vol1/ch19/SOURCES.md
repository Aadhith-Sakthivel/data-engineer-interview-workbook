# Chapter 19 sources


| Topic | Source |
|---|---|
| Parquet layout (row groups, column chunks, footer written after data) | https://parquet.apache.org/docs/file-format/ |
| ORC stripes, footer, stripe/row-group statistics | https://orc.apache.org/specification/ORCv1/ |
| S3 strong read-after-write (PUT/DELETE/LIST), single-key atomicity, no locking between concurrent writers | https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html |
| S3 conditional writes (If-None-Match / If-Match, 412 on conflict) | https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html |
| ADLS hierarchical namespace: directory operations update a single entry | https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-namespace |
| Iceberg spec: optimistic commits, retry on stale base, snapshots, format v1/v2/v3, field IDs | https://github.com/apache/iceberg/blob/main/format/spec.md |
| Iceberg reliability: atomic swap of metadata file, validation on retry | https://github.com/apache/iceberg/blob/main/docs/docs/reliability.md |
| Iceberg schema evolution (metadata-only, ID-based) | https://github.com/apache/iceberg/blob/main/docs/docs/evolution.md |
| Iceberg hidden partitioning, partition evolution | https://github.com/apache/iceberg/blob/main/docs/docs/partitioning.md |
| Iceberg maintenance (expire snapshots, orphan files, compaction) | https://github.com/apache/iceberg/blob/main/docs/docs/maintenance.md (site docs 1.11.0) |
| Iceberg REST catalog multi-table commit (`/v1/{prefix}/transactions/commit`) | https://github.com/apache/iceberg/blob/main/open-api/rest-catalog-open-api.yaml |
| Delta protocol: `_delta_log`, atomic versions, column mapping, deletion vectors | https://github.com/delta-io/delta/blob/master/PROTOCOL.md |
| Delta storage requirements; S3 single-driver default; DynamoDB LogStore | https://docs.delta.io/latest/delta-storage.html |
| Delta concurrency control and exceptions | https://docs.delta.io/latest/concurrency-control.html |
| Delta column mapping enablement (reader 2 / writer 5) | https://docs.delta.io/latest/delta-column-mapping.html |
| Delta DROP FEATURE (columnMapping droppable, Delta 3.3+) | https://docs.delta.io/latest/delta-drop-feature.html |
| Delta VACUUM, 7-day default, retention check | https://docs.delta.io/latest/delta-utility.html |
| Delta log retention 30 days, deleted-file retention 7 days | https://docs.delta.io/latest/delta-batch.html |
| Delta deletion vectors, REORG TABLE ... APPLY (PURGE) | https://docs.delta.io/latest/delta-deletion-vectors.html |
| Delta OPTIMIZE, Z-order | https://docs.delta.io/latest/optimizations-oss.html |
| Delta liquid clustering (3.1.0+) | https://docs.delta.io/latest/delta-clustering.html |
| Hudi table types (CoW/MoR), query types (docs 1.2.1) | https://hudi.apache.org/docs/table_types |
| Hudi timeline (.hoodie/timeline) | https://hudi.apache.org/docs/timeline |
| Hudi concurrency: single writer default, OCC + lock provider, NBCC | https://hudi.apache.org/docs/concurrency_control |

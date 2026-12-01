# Spark tuning guide

Recommended settings for batch jobs on the Big Data cluster.

## Executors

| Setting | Value |
|---|---|
| `spark.executor.memory` | 8g |
| `spark.executor.cores` | 4 |
| `spark.executor.memoryOverhead` | 1g |
| `spark.dynamicAllocation.enabled` | true |
| `spark.dynamicAllocation.maxExecutors` | 40 |

## Serialization

Use Kryo for all jobs:

```properties
spark.serializer=org.apache.spark.serializer.KryoSerializer
```

## File sizes

- Write output files of around 256 MB. Too many small files slow down the NameNode.
- Use `coalesce` before writing daily reports.

## Caching

Cache only DataFrames that are reused more than once in the same job, and call `unpersist` when done.
